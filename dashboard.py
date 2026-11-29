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
COLORS=['#007b78','#dd6b20','#5846a5','#36689a']


def operations_chart(day: str):
    """Return a Plotly bar chart of mean pickups per observed hour for a weekday or all days."""
    ops=pd.read_csv(OUT/'weekday.csv')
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
    all_groups=pd.read_csv(OUT/'weekday.csv')
    weekly=all_groups.pivot(index='weekday',columns='hour',values='trips_per_hour').reindex(DAYS)
    charts['Weekly rhythm']=px.imshow(weekly,aspect='auto',color_continuous_scale='Teal',
        title='Mean recorded pickups · local weekday and hour',labels={'color':'Trips/hour'})
    charges=all_groups.pivot(index='weekday',columns='hour',values='charges').reindex(DAYS)
    charts['Charges']=px.imshow(charges,aspect='auto',color_continuous_scale='Blues',
        title='Total recorded charges · March, USD',labels={'color':'USD'})
    sets=pd.read_csv(OUT/'itemsets.csv').query('size >= 2').head(8)
    charts['Baskets']=px.bar(sets.iloc[::-1],x='support',y='itemset',orientation='h',title='Most common combinations · eligible trips')
    rules=pd.read_csv(OUT/'rules.csv').head(8)
    rules['rule']=rules.antecedent+' → '+rules.consequent
    charts['Rules']=px.bar(rules.iloc[::-1],x='lift',y='rule',orientation='h',hover_data=['support','confidence'],title='Associations above baseline prevalence')
    charts['Forecast']=px.line(pd.read_csv(OUT/'forecast.csv'),x='ds',y=['y','prophet','weekly_naive'],title='Next-day forecasts · seven daily origins',labels={'value':'Pickups per hour','ds':'Local pickup time','variable':'Series'})
    charts['April outlook']=px.line(pd.read_csv(OUT/'next_day.csv'),x='ds',y=['weekly_naive','prophet'],
        title='April 1 outlook · issued from March data, unscored',
        labels={'value':'Forecast pickups per hour','ds':'New York time','variable':'Model'})
    sample=pd.read_csv(OUT/'map.csv')
    sample['label']=sample.cluster.map(lambda c:'Noise' if c==-1 else f'Cluster {c}')
    charts['Hotspots']=px.scatter_mapbox(sample,lat='lat',lon='lon',color='label',zoom=9.5,opacity=.65,mapbox_style='carto-positron',color_discrete_map={'Noise':'#a1a9aa'},title='Sampled pickups · OPTICS, 250 m / 20 points',height=580)
    daily=pd.read_csv(OUT/'daily_weather.csv')
    for field,target,title in [('TMAX','trips_per_hour','Daily high temperature and pickup intensity'),('PRCP','trips','Precipitation and daily pickups'),('PRCP','mean_minutes','Precipitation and mean duration')]:
        charts[title]=px.scatter(daily,x=field,y=target,hover_data=['date'],title=title,labels={'TMAX':'Daily maximum (°C)','PRCP':'Precipitation (mm)','trips_per_hour':'Trips per elapsed hour','trips':'Trips per day','mean_minutes':'Mean duration (minutes)'})
    for fig in charts.values():
        fig.update_layout(template='plotly_white',font_family='Arial',margin=dict(l=35,r=20,b=45,t=60),paper_bgcolor='#ffffff')
    return charts


def create_app() -> Dash:
    """Build a Dash app from saved tables; return the app with a weekday callback."""
    figures=build_figures()
    audit=json.loads((OUT/'audit.json').read_text())
    app=Dash(__name__,title=TITLE)
    app.layout=html.Main([
        html.Header([html.Small('MOBILITY ANALYTICS   /   MARCH 2016'),html.H1(TITLE),html.P('NYC Yellow Taxi Trip Data'),html.P(TEAM)],
                    style={'background':'#113544','color':'white','padding':'28px'}),
        html.H2(f"{audit['eligible_pickups']:,} recorded pickups"),
        html.P(f"{audit['eligible_baskets']:,} eligible baskets · 8,000 mapped observations · 24-hour forecast horizon"),
        html.Label('Operations chart · select local weekday'),dcc.Dropdown(['All weekdays']+DAYS,'All weekdays',id='weekday',clearable=False),
        dcc.Graph(id='operations',figure=figures['Operations']),
        dcc.Tabs([dcc.Tab(label=label,children=[dcc.Graph(figure=figures[name]) for name in names])
                  for label,names in [('Week and charges',['Weekly rhythm','Charges']),
                       ('Trip patterns',['Baskets','Rules']),('Forecast',['Forecast','April outlook']),('Pickup map',['Hotspots']),
                       ('Weather',list(figures)[-3:])]])],
        style={'maxWidth':'1180px','margin':'auto','fontFamily':'Arial','color':'#163848'})
    @app.callback(Output('operations','figure'),Input('weekday','value'))
    def filter_operations(day: str):
        """Return the operations chart for the selected weekday string."""
        return operations_chart(day)
    return app


def export_evidence() -> Path:
    """Write HTML evidence with embedded Plotly and all result panels; return saved path."""
    figures=build_figures()
    path=OUT/'Bourrey_dashboard.html'
    intro=f'<meta charset="utf-8"><title>{TITLE}</title><style>body{{max-width:1150px;margin:auto;font:16px Arial;color:#143849}}header{{padding:32px;background:#143849;color:white}}</style><header><h1>{TITLE}</h1>NYC Yellow Taxi Trip Data · March 2016<p>{TEAM}</p></header>'
    intro+= '<p>Snapshot · pan, zoom and hover are available. The weekday selector runs in the live Dash app. Map background tiles need internet.</p>'
    path.write_text(intro+''.join(pio.to_html(fig,full_html=False,include_plotlyjs=i==0) for i,fig in enumerate(figures.values())),encoding='utf-8')
    return path


if __name__=='__main__':
    create_app().run(debug=False)

