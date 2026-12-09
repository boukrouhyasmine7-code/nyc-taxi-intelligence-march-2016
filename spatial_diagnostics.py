# Purpose: compare several definitions of a hotspot on the exact same saved sample.
# No raw taxi CSV is needed for this follow-up diagnostic.
"""Compare density extractions on the same verified sample."""
import numpy as np
import pandas as pd
from sklearn.cluster import OPTICS, cluster_optics_dbscan, cluster_optics_xi
from analysis_pipeline import OUT

def compare_density() -> pd.DataFrame:
    """Fit one OPTICS ordering to saved sample coordinates; save assignments and summary."""
    # Reuse the 8,000 pickup points saved by the pipeline instead of resampling.
    points=pd.read_csv(OUT/'map.csv')
    # Fit one OPTICS ordering using Haversine distance. Convert coordinates and
    # the 500-metre search limit to radians for the fit.
    model=OPTICS(min_samples=20,max_eps=500/6371008.8,metric='haversine',algorithm='ball_tree').fit(np.radians(points[['lat','lon']]))
    order=model.ordering_
    # Save reachability in OPTICS visit order, expressed back in metres.
    pd.DataFrame({'position':range(len(order)),'distance_m':model.reachability_[order]*6371008.8}).to_csv(OUT/'reachability.csv',index=False)
    labels=points[['lat','lon']].copy()
    # Compare three fixed-radius, DBSCAN-style extractions from that same ordering.
    for radius in [150,250,400]:
        labels[f'{radius} m']=cluster_optics_dbscan(reachability=model.reachability_,core_distances=model.core_distances_,ordering=order,eps=radius/6371008.8)
    # Check that the 250 m reference matches the saved pipeline labels exactly.
    if not np.array_equal(labels['250 m'],points.cluster):
        raise ValueError('Reference extraction changed')
    # Xi uses relative changes in reachability, rather than a fixed distance cut.
    for xi in [.03,.05,.10]:
        labels[f'Xi {xi:.2f}'],_=cluster_optics_xi(reachability=model.reachability_,predecessor=model.predecessor_,ordering=order,min_samples=20,min_cluster_size=40,xi=xi)
    rows=[]
    # Count nonnegative cluster labels and summarize noise and largest-cluster share.
    # These percentages describe the sample, not the entire city.
    for name in labels.columns[2:]:
        counts=labels.loc[labels[name]>=0,name].value_counts()
        rows.append((name,len(counts),(labels[name]<0).mean(),counts.max()/len(points)))
    # Save per-point labels for maps and the small comparison table for the notebook.
    labels.to_csv(OUT/'spatial_comparison.csv',index=False)
    result=pd.DataFrame(rows,columns=['extraction','clusters','noise_share','largest_share'])
    result.to_csv(OUT/'extractions.csv',index=False)
    return result

# Running this file directly recomputes only the spatial comparison.
if __name__=='__main__':
    print(compare_density().to_string(index=False))
