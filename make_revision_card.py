"""Draw the team's one-page visual revision card."""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
import numpy as np


def revision_card(destination: Path) -> None:
    """Write a printable PDF to destination illustrating the seven concepts used in the defense."""
    fig,axes=plt.subplots(4,2,figsize=(11.7,12))
    fig.subplots_adjust(left=.065,right=.97,top=.9,bottom=.05,hspace=.63,wspace=.26)
    fig.text(.065,.955,'NYC Taxi Intelligence',size=25,weight='bold',color='#173b49')
    fig.text(.066,.925,'Visual revision card  /  examples use illustrative numbers unless marked March',size=12)
    for ax in axes.flat:
        ax.set_xlim(0,10);ax.set_ylim(0,6);ax.axis('off')
    ax=axes[0,0];ax.set_title('1   KDD',loc='left',weight='bold')
    for i,(x,y,label) in enumerate([(1.7,4.7,'Select'),(5,4.7,'Clean'),(8.2,4.7,'Transform'),(8.2,2,'Mine'),(4.8,2,'Evaluate')]):
        ax.text(x,y,label,ha='center',va='center',bbox=dict(boxstyle='round,pad=.4',facecolor='#d8eeec',edgecolor='none'))
    for p,q in [((2.7,4.7),(4,4.7)),((5.9,4.7),(6.8,4.7)),((8.2,4),(8.2,2.7)),((7.2,2),(6.2,2))]:
        ax.annotate('',q,p,arrowprops={'arrowstyle':'->'})
    ax=axes[0,1];ax.set_title('2   GroupBy pools counts',loc='left',weight='bold')
    ax.barh([4.5,3], [3,1],left=2,color='#198981',height=.7)
    ax.text(.1,4.35,'Mon 1');ax.text(.1,2.85,'Mon 2');ax.text(5.3,4.35,'3 rides / $36');ax.text(3.3,2.85,'1 ride / $20')
    ax.text(.1,1,'Pooled mean fare = ($36 + $20) / 4 = $14',weight='bold')
    ax=axes[1,0];ax.set_title('3   Apriori prunes supersets',loc='left',weight='bold')
    ax.text(.1,4.5,'A       B       C',size=17)
    ax.text(.1,2.9,'AB      AC      BC',size=15)
    ax.text(.1,1.3,'ABC',size=15,color='#a84e32')
    ax.text(4.7,3.6,'If AC is infrequent,\nABC cannot reach\nthe support floor.',va='center')
    ax.plot([.2,1.4],[1.3,1.3],color='#a84e32',lw=2)
    ax=axes[1,1];ax.set_title('4   Association rules',loc='left',weight='bold')
    ax.add_patch(Circle((3.4,3.4),1.8,color='#198981',alpha=.5));ax.add_patch(Circle((5.25,3.4),1.6,color='#e79852',alpha=.5))
    ax.text(2.35,3.4,'A');ax.text(5.7,3.4,'B');ax.text(4.03,3.4,'30')
    ax.text(.1,.45,'In 100 rides: A = 50, B = 40.  Lift = (30/50)/(40/100) = 1.5',size=9.3)
    ax=axes[2,0];ax.set_title('5   Forecast from a fixed origin',loc='left',weight='bold')
    x=np.arange(13);y=2.6+.8*np.sin(x)
    ax.plot(x[:9]*.75,y[:9],color='#173b49',lw=2.5);ax.plot(x[8:]*.75,y[8:],'--',color='#d97d38',lw=2.5)
    ax.axvline(6,ymin=.17,ymax=.8,color='#888');ax.text(.1,4.8,'Earlier observations');ax.text(6.2,4.8,'Next 24 h');ax.text(.1,.4,'Fit before midnight. Score against later actuals.')
    ax=axes[2,1];ax.set_title('6   OPTICS / DBSCAN radius cut',loc='left',weight='bold')
    ax.plot([1,2.2,3.1,8],[3]*4,'o',color='#198981',ms=9);ax.add_patch(Circle((2.2,3),1.5,fill=False,ls='--',color='#173b49'))
    ax.text(.3,.8,'border / core / border');ax.text(7.5,.8,'noise');ax.text(.1,5,'Minimum count = 3, including the point itself.')
    ax=axes[3,0];ax.set_title('7   Dashboard architecture',loc='left',weight='bold')
    for y,label in [(4.9,'Verified CSV + daily weather'),(3.4,'Analysis functions → compact tables'),(1.9,'Notebook  /  live Dash  /  slides')]:
        ax.text(.2,y,label,bbox=dict(facecolor='#d8eeec',edgecolor='none',pad=4))
    ax.text(.2,.45,'The weekday selector changes the operations chart.')
    ax=axes[3,1];ax.set_title('March results to defend',loc='left',weight='bold')
    ax.text(.1,5,'12,210,917 valid pickup times\n743 hourly observations\n168 held-out hours\nMAE: weekly naive 1,176; Prophet 2,671\n8,000 mapped pickups; 31 groups at 150 m',va='top',linespacing=1.55,color='#173b49')
    fig.savefig(destination);plt.close(fig)


if __name__=='__main__':
    revision_card(Path('study/Revision_card.pdf'))
