"""Render six wide PDF slides and speaking notes from the actual saved analyses."""
from pathlib import Path
import json
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import pandas as pd

OUT=Path('outputs')
NAVY='#163848'
TEAL='#007d78'
ORANGE='#c36025'
DAYS=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']


def page(title: str, kicker: str, number: int):
    """Start a 16:9 slide; return its figure and standard chart axes."""
    fig=plt.figure(figsize=(12.8,7.2),facecolor='#faf9f6')
    fig.text(.06,.91,kicker.upper(),fontsize=11,color=TEAL,weight='bold')
    fig.text(.06,.81,title,fontsize=29,color=NAVY,weight='bold')
    fig.text(.06,.04,'NYC TAXI INTELLIGENCE     /     MARCH 2016',fontsize=9,color=NAVY)
    fig.text(.91,.04,f'{number} / 6',fontsize=9,color=NAVY)
    return fig,fig.add_axes([.09,.18,.83,.51])


def slides() -> None:
    """Read result tables; generate Bourrey_slides.pdf for a five-minute four-speaker presentation."""
    counts=json.loads((OUT/'audit.json').read_text())
    ops=pd.read_csv(OUT/'weekday.csv')
    rules=pd.read_csv(OUT/'rules.csv')
    forecasts=pd.read_csv(OUT/'forecast.csv',parse_dates=['ds'])
    scores=pd.read_csv(OUT/'scores.csv').set_index('model')
    points=pd.read_csv(OUT/'map.csv')
    sensitivity=pd.read_csv(OUT/'sensitivity.csv').query('min_samples==20 and radius_m==250').iloc[0]
    corr=pd.read_csv(OUT/'correlations.csv',index_col=0)
    with PdfPages('Bourrey_slides.pdf') as pdf:
        fig,ax=page('Where and when do yellow taxis pick up riders?','Decision • dispatch planning',1)
        ax.axis('off')
        ax.text(0,.73,f"{counts['raw']:,}",fontsize=58,weight='bold',color=TEAL)
        ax.text(0,.53,'provider-reported trip records  /  March 2016  /  New York City',fontsize=20,color=NAVY)
        ax.text(0,.26,'A next-day shift planner needs an hourly workload estimate and a map of pickup density.',fontsize=15)
        ax.text(0,.05,'Yasmine Boukrouh   ·   Maya Bourrey (leader)   ·   Maxence Milleker   ·   Inès Garcia',fontsize=14)
        pdf.savefig(fig);plt.close(fig)
        fig,ax=page('One file, different analytical populations','KDD • selection and preprocessing',2)
        ax.axis('off')
        for y,label,n in [(.8,'Valid local pickup times',counts['eligible_pickups']),(.53,'Eligible categorical baskets',counts['eligible_baskets']),(.26,'Pickups within map window',counts['eligible_local_map'])]:
            ax.text(0,y,label,fontsize=21,color=NAVY)
            ax.text(.94,y,f'{n:,}',ha='right',fontsize=23,color=TEAL,weight='bold')
        ax.text(0,-.02,'743 elapsed hours  •  March 13 skipped 02:00  •  8,000 seeded pickup points for clustering',fontsize=14)
        pdf.savefig(fig);plt.close(fig)
        fig,ax=page('Friday evenings carry the highest hourly load','Operations • grouping and Apriori',3)
        matrix=ops.pivot(index='weekday',columns='hour',values='trips_per_hour').reindex(DAYS)
        chart=ax.imshow(matrix,aspect='auto',cmap='YlGnBu')
        ax.set_yticks(range(7),[d[:3] for d in DAYS]);ax.set_xlabel('New York pickup hour')
        fig.colorbar(chart,ax=ax,label='Mean pickups / observed hour')
        fig.text(.09,.095,f"Cash → under 2 miles: {rules.iloc[0].confidence:.1%} confidence, {rules.iloc[0].lift:.2f}× lift.",fontsize=15,color=NAVY)
        pdf.savefig(fig);plt.close(fig)
        fig,ax=page('Last week’s matching hour wins this test','Forecast • seven daily origins, 24 hours each',4)
        for col,label,color in [('y','Observed',NAVY),('weekly_naive','Prior week',TEAL),('prophet','Prophet',ORANGE)]:
            ax.plot(forecasts.ds,forecasts[col],label=label,color=color,lw=1.8)
        ax.legend(ncol=3,loc='upper center',bbox_to_anchor=(.5,1.17),frameon=False)
        ax.set_ylabel('Pickups / hour');ax.tick_params(axis='x',labelsize=9)
        fig.text(.09,.095,f"Mean absolute error: prior week {scores.loc['weekly_naive','MAE']:,.0f}   |   Prophet {scores.loc['prophet','MAE']:,.0f} trips/hour",fontsize=15,color=NAVY)
        pdf.savefig(fig);plt.close(fig)
        fig,ax=page('Pickup density changes with geographic scale','Spatial • OPTICS on 8,000 sampled pickups',5)
        ax.set_position([.10,.17,.48,.55])
        noise=points.cluster<0
        ax.scatter(points.loc[noise,'lon'],points.loc[noise,'lat'],s=2,c='#bdc4c5')
        ax.scatter(points.loc[~noise,'lon'],points.loc[~noise,'lat'],s=3,c=points.loc[~noise,'cluster'],cmap='tab20')
        ax.set_xlabel('Longitude (degrees)');ax.set_ylabel('Latitude (degrees)');ax.set_aspect(1.32)
        fig.text(.60,.60,f'{int(sensitivity.clusters)} clusters',fontsize=28,color=TEAL,weight='bold')
        fig.text(.60,.49,f'{sensitivity.noise_share:.1%} noise (gray)',fontsize=20,color=NAVY)
        fig.text(.60,.37,'250 metres  /  20 neighbors',fontsize=17,color=NAVY)
        fig.text(.60,.24,'Colors distinguish extracted groups.\nBounds and sampling affect density.',fontsize=14)
        pdf.savefig(fig);plt.close(fig)
        fig,ax=page('What a dispatcher can take from March','Weather • dashboard • limits',6)
        ax.axis('off')
        for y,head,body in [(.86,'Plan around observed peaks','Compare weekday/hour rates and check the live weekday selector.'),(.53,'Keep the weekly benchmark','Evaluate more months before choosing a forecasting model for deployment.'),(.20,'Treat weather as context',f"Central Park rain versus daily pickups: r = {corr.loc['PRCP','trips']:.2f} across 31 days.")]:
            ax.text(0,y,head,fontsize=21,weight='bold',color=TEAL)
            ax.text(0,y-.13,body,fontsize=15,color=NAVY)
        pdf.savefig(fig);plt.close(fig)


if __name__=='__main__':
    slides()
