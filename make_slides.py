"""Build the editable 12-slide academic edition from the verified result tables."""
from pathlib import Path
from io import BytesIO
from PIL import Image, ImageOps, ImageDraw
import pandas as pd
from pptx import Presentation
from pptx.util import Inches,Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.chart import XL_CHART_TYPE,XL_LEGEND_POSITION
from pptx.chart.data import CategoryChartData

P=Path('presentation')
O=Path('outputs')
deck=Presentation()
deck.slide_width=Inches(13.333);deck.slide_height=Inches(7.5)
BLACK='202124';IVORY='F8F6EE';GOLD='FFC329';GRAY='585D60'

def rgb(hexcode: str):
    """Convert a six-digit color string into a PowerPoint RGB value."""
    return RGBColor.from_string(hexcode)
def rect(s,x,y,w,h,color):
    """Add a filled rectangle to slide s, positioned in inches."""
    r=s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    r.fill.solid();r.fill.fore_color.rgb=rgb(color);r.line.fill.background()
def txt(s,x,y,w,h,value,size=20,color=BLACK,bold=False):
    """Add an editable text box with given inch bounds and point size."""
    box=s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    box.text_frame.word_wrap=True
    box.text_frame.margin_left=box.text_frame.margin_right=0
    para=box.text_frame.paragraphs[0];para.text=value
    para.font.name='Arial';para.font.size=Pt(size);para.font.bold=bold;para.font.color.rgb=rgb(color)
def pic(s,source,x,y,w,h):
    """Crop a file or PIL image to the requested aspect ratio and embed it in the slide."""
    im=Image.open(source) if isinstance(source,Path) else source
    im=ImageOps.fit(im.convert('RGB'),(int(w*130),int(h*130)))
    data=BytesIO();im.save(data,'PNG');data.seek(0)
    s.shapes.add_picture(data, Inches(x), Inches(y), Inches(w), Inches(h))
def page(title,section):
    """Create an ivory editorial slide with title, section label and page folio."""
    s=deck.slides.add_slide(deck.slide_layouts[6]);rect(s,0,0,13.333,7.5,IVORY)
    rect(s,.55,.43,.14,.22,GOLD);txt(s,.8,.38,11,.45,section.upper(),13,GRAY,True)
    txt(s,.55,.93,12.2,1.1,title,36,BLACK,True)
    txt(s,.55,7.08,10,.25,'NYC TAXI INTELLIGENCE     /     MARCH 2016',10,GRAY)
    txt(s,12.15,7.04,.65,.28,f'{len(deck.slides):02d}',12,GRAY)
    return s
def chart(s,kind,labels,series,x,y,w,h):
    """Add an editable chart from ordered categories and numerical series."""
    data=CategoryChartData();data.categories=list(labels)
    for label,values in series.items(): data.add_series(label,list(values))
    c=s.shapes.add_chart(kind, Inches(x), Inches(y), Inches(w), Inches(h),data).chart
    c.has_legend=len(series)>1;c.chart_style=10
    if c.has_legend:
        c.legend.position=XL_LEGEND_POSITION.BOTTOM
        c.legend.include_in_layout=True
    c.value_axis.minimum_scale=0
    for i,ser in enumerate(c.series):
        hue=[BLACK,'D39200','658397'][i%3]
        ser.format.fill.solid();ser.format.fill.fore_color.rgb=rgb(hue)
        ser.format.line.color.rgb=rgb(hue)
    c.category_axis.tick_labels.font.size=Pt(10);c.value_axis.tick_labels.font.size=Pt(10)
    return c
def note(s,y,heading,body):
    """Add one annotated takeaway line with a yellow marker."""
    rect(s,.65,y,.12,.53,GOLD);txt(s,.98,y-.05,3.5,.7,heading,21,BLACK,True);txt(s,4.55,y-.05,7.9,.9,body,19)
def maps():
    """Draw matched local pickup footprints at three extractions on identical coordinates."""
    frame=pd.read_csv(O/'spatial_comparison.csv')
    canvas=Image.new('RGB',(1200,450),'#f8f6ee');draw=ImageDraw.Draw(canvas)
    for i,col in enumerate(['150 m','250 m','Xi 0.05']):
        subset=frame.sort_values(col)
        for lon,lat,label in subset[['lon','lat',col]].itertuples(index=False,name=None):
            x=i*400+int((lon+74.3)/.65*395);y=int((40.95-lat)/.50*440)
            color='#c6c4bb' if label<0 else ['#9b6300','#222624','#5d8796','#bf6e43','#7e7056'][int(label)%5]
            draw.ellipse((x,y,x+2,y+2),fill=color)
    return canvas

s=deck.slides.add_slide(deck.slide_layouts[6]);rect(s,0,0,13.333,7.5,BLACK)
pic(s,P/'taxi.jpg',5.8,0,7.54,7.5)
txt(s,.55,.66,5,.5,'MARCH 2016  /  NEW YORK CITY',14,GOLD,True)
txt(s,.55,1.64,5.05,2.3,'NYC Taxi\nIntelligence',47,IVORY,True)
txt(s,.58,4.18,4.9,1.0,'Recorded pickups, daily forecasts and geographic concentrations',20,IVORY)
txt(s,.58,6.05,4.95,1,'Yasmine Boukrouh · Maya Bourrey\nMaxence Milleker · Inès Garcia',15,IVORY)
s=page('What should a dispatcher expect tomorrow?','The decision')
pic(s,P/'skyline.jpg',8.65,1.9,4.1,4.95)
txt(s,.68,2,7.3,1.25,'Before midnight, a planner needs an hourly workload estimate.',28,BLACK,True)
txt(s,.68,3.70,7.3,2,'Completed trips reveal when and where service happened. The records do not count waiting passengers or available taxis.',23)
s=page('Three dimensions of a recorded trip','Source  /  NYC Yellow Taxi Trip Data')
txt(s,.65,1.9,10,1.1,'12,210,952',58,BLACK,True)
txt(s,.72,3,11,.6,'provider reports   /   19 fields   /   one calendar month',22,GRAY)
for i,(k,v) in enumerate([('When','Local pickup and drop-off times'),('Where','Latitude and longitude'),('What','Distance, payments and charges')]):
    x=.7+i*4.2;rect(s,x,4.1,3.88,.07,GOLD);txt(s,x,4.4,3.8,.65,k,26,BLACK,True);txt(s,x,5.12,3.8,1.4,v,20)
s=page('Keep each denominator visible','KDD  /  selection → preparation → analysis → interpretation')
note(s,2.10,'12,210,917 pickups','Exclude 35 impossible local start times during the spring clock change.')
note(s,3.51,'12,139,599 baskets','Require eligible distance, party and payment information.')
note(s,4.92,'8,000 map points','Uniform seeded sample from 12,027,095 pickups inside the local study window.')
s=page('Friday’s pickup curve peaks at 19:00','Grouping  /  staffing reference')
f=pd.read_csv(O/'weekday.csv').query("weekday=='Friday'").sort_values('hour')
chart(s,XL_CHART_TYPE.COLUMN_CLUSTERED,f.hour.astype(str),{'Mean pickups/hour':f.trips_per_hour},.55,1.95,8.55,4.5)
txt(s,9.25,2.56,3.5,1,'27,260',42,BLACK,True);txt(s,9.3,3.60,3.3,2.2,'mean pickups at 19:00. Comparing observed hours adjusts for unequal weekday counts.',19)
s=page('Cash trips are slightly more often short','Apriori  /  trips under two miles')
r=pd.read_csv(O/'rules.csv').iloc[0]
chart(s,XL_CHART_TYPE.BAR_CLUSTERED,['All eligible rides','Cash rides'],{'Short rides (%)':[100*r.confidence/r.lift,100*r.confidence]},.6,2.05,7.85,4.35)
txt(s,9,2.62,3.5,1,'1.10×',44,BLACK,True);txt(s,9,3.65,3.55,2.4,'lift. Confidence is 62.3%, compared with about 56.7% short trips overall.',20)
s=page('Forecast an entire day before it starts','Prophet  /  chronological evaluation')
note(s,2.05,'At midnight','Fit daily and weekly seasonality plus a trend using only earlier observations.')
note(s,3.46,'Next 24 hours','Predict every local hour. Copy the matching hour from last week for the baseline.')
note(s,4.87,'Seven origins','Repeat March 25–31. Score all 168 predictions against recorded pickups.')
s=page('Last week’s matching hour wins the test','Forecast accuracy  /  trips per hour')
scores=pd.read_csv(O/'scores.csv').set_index('model')
chart(s,XL_CHART_TYPE.COLUMN_CLUSTERED,['MAE','RMSE'],{'Weekly baseline':scores.loc['weekly_naive'],'Prophet':scores.loc['prophet']},.62,2.02,8.0,4.55)
txt(s,9.1,2.58,3.55,.9,'1,176',43,BLACK,True);txt(s,9.1,3.65,3.45,2.25,'baseline MAE, versus 2,671 for Prophet. Test additional months before deployment.',20)
s=page('A hotspot depends on its geographic scale','OPTICS  /  same 8,000 pickups and 20 neighbors')
pic(s,maps(),.7,2.04,11.9,3.65)
for i,t in enumerate(['150 m  ·  31 groups','250 m  ·  8 groups','Xi 0.05  ·  36 groups']):txt(s,.9+i*4,5.7,3.8,.55,t,18,BLACK,True)
txt(s,.75,6.35,12,.52,'Use 150 m for local concentrations. At 250 m one connected group absorbs 89%; Xi leaves 74% unlabeled.',16)
s=page('A weak rainfall association across 31 days','External data  /  NOAA Central Park')
w=pd.read_csv(O/'daily_weather.csv')
from pptx.chart.data import XyChartData
data=XyChartData();series=data.add_series('Station-day')
for x,y in zip(w.PRCP,w.trips):series.add_data_point(x,y)
c=s.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER, Inches(.62), Inches(1.98), Inches(7.95), Inches(4.35),data).chart
c.has_legend=False;c.category_axis.has_title=True;c.category_axis.axis_title.text_frame.text='Daily precipitation (mm)'
c.value_axis.has_title=True;c.value_axis.axis_title.text_frame.text='Recorded pickups per day'
txt(s,9.05,2.55,3.5,.95,'−0.21',43,BLACK,True);txt(s,9.05,3.60,3.4,2.5,'Pearson correlation. One station and weekday differences limit interpretation.',19)
s=page('Move from the weekly rhythm to a single day','Live dashboard  /  demonstration')
pic(s,O/'live_dashboard.png',.65,1.93,7.90,4.77)
txt(s,8.86,2.24,3.88,1.45,'Select Sunday.',29,BLACK,True)
txt(s,8.86,3.47,3.9,2.71,'Read the hourly curve. Then open the pickup map. The weekday selector applies only to operations.',20)
s=page('Three decisions the evidence supports','Conclusions  /  March 2016')
note(s,2.05,'Staff around peaks','Use weekday-specific rates as a reference for served workload.')
note(s,3.46,'Keep the baseline','A simple weekly forecast beat Prophet over the observed test week.')
note(s,4.87,'Compare map scales','Treat density groups as investigation areas. Validate on new months and supply data.')
deck.save(P/'NYC_Taxi_Intelligence.pptx')

