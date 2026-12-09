# Purpose: turn saved outputs into Plotly figures, a live Dash app, and HTML evidence.
# This script presents the results; it does not run the analysis pipeline.
"""Interactive evidence and Dash application for the March taxi study."""
from pathlib import Path
import json
import pandas as pd
import plotly.express as px
import plotly.io as pio
from dash import Dash, Input, Output, dcc, html

OUT=Path('outputs')
TEAM='Yasmine Boukrouh · Maya Bourrey · Maxence Milleker · Inès Garcia'
TITLE='NYC Taxi Intelligence'
DAYS=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']
COLORS=['#cc9000','#292c31','#5846a5','#36689a']


# Keep the interpretation and units next to each evidence figure.
CAPTIONS={'Operations':'Mean trips per observed local hour adjusts for unequal weekday counts.',
    'Weekly rhythm':'Each cell averages observed pickups for one weekday and clock hour.',
    'Charges':'Sum of recorded passenger charges in USD, including taxes and fees.',
    'Baskets':'Support is the share of eligible trips containing the combination.',
    'Rules':'Lift compares conditional prevalence with the overall prevalence. One means no enrichment.',
    'Forecast':'Observed pickups and two forecasts issued before each target day.',
    'April outlook':'Issued after March 31. April observations are outside the source file.',
    'Hotspots':'Color identifies density-connected groups at 150 metres. Gray marks sample points outside them.',
    'Daily high temperature and pickup intensity':'One point per Central Park station-day, with trips divided by elapsed hours.',
    'Precipitation and daily pickups':'Rain in millimetres versus all time-eligible daily pickups.',
    'Precipitation and mean duration':'Daily minutes pooled over positive eligible durations.'}


def operations_chart(day: str):
    """Return a Plotly bar chart of mean pickups per observed hour for a weekday or all days."""
    ops=pd.read_csv(OUT/'weekday.csv')
    # For all weekdays, average the observed hours directly. Averaging seven
    # weekday means equally would ignore the different numbers of weekdays.
    if day=='All weekdays':
        hourly=pd.read_csv(OUT/'hourly.csv',parse_dates=['local_hour'])
        ops=hourly.groupby(hourly.local_hour.dt.hour).trips.mean().rename('trips_per_hour').rename_axis('hour').reset_index()
    else:
        ops=ops[ops.weekday==day]
    fig=px.bar(ops,x='hour',y='trips_per_hour',title=f'Recorded pickups by local hour · {day}',labels={'hour':'Pickup hour (New York)','trips_per_hour':'Mean trips per observed hour'},color_discrete_sequence=COLORS)
    return fig.update_layout(template='plotly_white')


def build_figures(day: str='All weekdays') -> dict:
    """Read verified CSV outputs; return labeled Plotly figures. Day selection affects only the operations chart."""
    charts={'Operations':operations_chart(day)}
    # Reshape the saved weekday/hour results into matrices for the two heatmaps.
    all_groups=pd.read_csv(OUT/'weekday.csv')
    weekly=all_groups.pivot(index='weekday',columns='hour',values='trips_per_hour').reindex(DAYS)
    charts['Weekly rhythm']=px.imshow(weekly,aspect='auto',color_continuous_scale=['#faf6e8','#f5bd25','#483411'],
        title='Mean recorded pickups · local weekday and hour',labels={'color':'Trips/hour'})
    charges=all_groups.pivot(index='weekday',columns='hour',values='charges').reindex(DAYS)
    charts['Charges']=px.imshow(charges,aspect='auto',color_continuous_scale='Blues',
        title='Total recorded charges · March, USD',labels={'color':'USD'})
    # Select readable previews of frequent itemsets and rules, using saved metrics.
    sets=pd.read_csv(OUT/'itemsets.csv').query('size >= 2').head(8)
    charts['Baskets']=px.bar(sets.iloc[::-1],x='support',y='itemset',orientation='h',title='Most common combinations · eligible trips')
    rules=pd.read_csv(OUT/'rules.csv').head(8)
    rules['rule']=rules.antecedent+' → '+rules.consequent
    charts['Rules']=px.bar(rules.iloc[::-1],x='lift',y='rule',orientation='h',hover_data=['support','confidence'],title='Associations above baseline prevalence')
    # Keep the scored March backtest separate from the unscored April outlook.
    charts['Forecast']=px.line(pd.read_csv(OUT/'forecast.csv'),x='ds',y=['y','prophet','weekly_naive'],title='Next-day forecasts · seven daily origins',labels={'value':'Pickups per hour','ds':'Local pickup time','variable':'Series'})
    charts['April outlook']=px.line(pd.read_csv(OUT/'next_day.csv'),x='ds',y=['weekly_naive','prophet'],
        title='April 1 outlook · issued from March data, unscored',
        labels={'value':'Forecast pickups per hour','ds':'New York time','variable':'Model'})
    # Plot the diagnostic 150 m extraction. Label unclustered points as noise.
    sample=pd.read_csv(OUT/'spatial_comparison.csv').rename(columns={'150 m':'cluster'})
    sample['label']=sample.cluster.map(lambda c:'Noise' if c==-1 else f'Cluster {c}')
    charts['Hotspots']=px.scatter_mapbox(sample,lat='lat',lon='lon',color='label',zoom=9.5,opacity=.65,mapbox_style='carto-positron',color_discrete_map={'Noise':'#a1a9aa'},title='Sampled pickups · OPTICS, 150 m / 20 points',height=580)
    # Each weather marker represents one Central Park observation and taxi date.
    daily=pd.read_csv(OUT/'daily_weather.csv')
    for field,target,title in [('TMAX','trips_per_hour','Daily high temperature and pickup intensity'),('PRCP','trips','Precipitation and daily pickups'),('PRCP','mean_minutes','Precipitation and mean duration')]:
        charts[title]=px.scatter(daily,x=field,y=target,hover_data=['date'],title=title,labels={'TMAX':'Daily maximum (°C)','PRCP':'Precipitation (mm)','trips_per_hour':'Trips per elapsed hour','trips':'Trips per day','mean_minutes':'Mean duration (minutes)'})
    # Give all figures consistent labels and appearance before returning them.
    for fig in charts.values():
        fig.update_layout(template='plotly_white',font_family='Arial',colorway=['#c48900','#282c34','#b34c39','#517684'],margin=dict(l=35,r=20,b=45,t=60),paper_bgcolor='#ffffff')
    return charts


def create_app() -> Dash:
    """Build a Dash app from saved tables; return the app with a weekday callback."""
    # Build the charts and load the audit count used in the dashboard header.
    figures=build_figures()
    audit=json.loads((OUT/'audit.json').read_text())
    app=Dash(__name__,title=TITLE)
    app.layout=html.Main([
        html.Header([html.Small('NEW YORK CITY   /   MARCH 2016'),html.H1(TITLE),html.P('NYC Yellow Taxi Trip Data'),html.P(TEAM)]),
        html.Div([html.Article([html.Strong(value),html.Span(label)]) for value,label in [
            (f"{audit['eligible_pickups']:,}",'Time-eligible pickups'),('27,260','Mean Friday pickups at 19:00'),
            ('1,176','Weekly baseline MAE · trips/hour'),('8,000','Pickups sampled for the map')]],className='cards'),
        # The weekday selector is paired with just the Operations graph.
        html.P('Compare observed workload across local hours. The weekday control changes this chart only.'),
        html.Label('Operations chart · select local weekday'),dcc.Dropdown(['All weekdays']+DAYS,'All weekdays',id='weekday',clearable=False),
        dcc.Graph(id='operations',figure=figures['Operations']),
        # The remaining figures live in tabs and do not depend on the selector.
        dcc.Tabs([dcc.Tab(label=label,children=[html.P(CAPTIONS[name]) if i==0 else dcc.Graph(figure=figures[name]) for name in names for i in (0,1)])
                  for label,names in [('Week and charges',['Weekly rhythm','Charges']),
                       ('Trip patterns',['Baskets','Rules']),('Forecast',['Forecast','April outlook']),('Pickup map',['Hotspots']),
                       ('Weather',list(figures)[-3:])]])],
        style={'maxWidth':'1180px','margin':'auto','fontFamily':'Arial','color':'#163848'})
    # Dash calls this function when the weekday value changes and replaces only
    # the Operations figure. It reads saved tables rather than rebuilding results.
    @app.callback(Output('operations','figure'),Input('weekday','value'))
    def filter_operations(day: str):
        """Return the operations chart for the selected weekday string."""
        return operations_chart(day)
    return app


def export_evidence() -> Path:
    """Write HTML evidence with embedded Plotly and all result panels; return saved path."""
    # Export all evidence panels into a standalone HTML file with Plotly embedded.
    # Hover and zoom work there; the server-side weekday selector needs Dash.
    figures=build_figures()
    path=Path('submission/Boukrouh_dashboard.html')
    path.parent.mkdir(exist_ok=True)
    css=Path('assets/mobility.css').read_text(encoding='utf-8-sig')
    intro=f'<meta charset="utf-8"><title>{TITLE}</title><style>{css}</style><main><header><small>NEW YORK CITY / MARCH 2016</small><h1>{TITLE}</h1><p>NYC Yellow Taxi Trip Data</p>{TEAM}</header>'
    intro+='<div class="cards"><article><strong>12,210,917</strong>Time-eligible pickups</article><article><strong>1,176</strong>Weekly baseline MAE · trips/hour</article><article><strong>8,000</strong>Sampled pickups</article></div><p>Interactive evidence: hover, zoom and legends work in this file. Weekday selection runs in Dash. Map tiles require internet.</p>'
    # Embed the Plotly JavaScript bundle once, on the first figure only.
    panels=[f'<section><h2>{name}</h2><p>{CAPTIONS[name]}</p>'+pio.to_html(fig,full_html=False,include_plotlyjs=i==0)+'</section>' for i,(name,fig) in enumerate(figures.items())]
    path.write_text(intro+''.join(panels)+'</main>',encoding='utf-8')
    return path


# Running this file directly starts the live local Dash server.
if __name__=='__main__':
    create_app().run(debug=False)

