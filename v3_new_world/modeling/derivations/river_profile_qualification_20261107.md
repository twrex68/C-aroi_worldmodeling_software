# Longitudinal guidance qualification, 7 November 2026

Author approved qualification, not production adoption. Extend F123 as F124;
all inherited function ASTs remain exact. No terrain or original GIS is changed.

Primary source: Schwanghart & Scherler (2017), *Bumps in river profiles*,
[Earth Surface Dynamics 5, 821–839](https://esurf.copernicus.org/articles/5/821/2017/esurf-5-821-2017.html),
Appendices A1, A3 and A4. Publisher XML and extracted text retained under
`river_profile_source_read_20261107`. Paper is CC BY 4.0. This code independently
expresses the published equations; no GPL TopoToolbox code is copied or installed.

Let z be measured heights in metres, h unknown guide heights, and u,v nonnegative
residuals: h+u-v=z. Minimize tau sum(u)+(1-tau)sum(v)+||s C h||².
For adjacent lengths a,b metres, one row of C is
`[2/(a(a+b)), -2/(ab), 2/(b(a+b))]`, in inverse square metres.
Use the Appendix A4 discrete formulation with `s=dx² K sqrt(n/p)`;
the squared roughness multiplier is s². Do not confuse s with s² when
translating the continuous objective. K is a numerical smoothing choice, not
a physical constant; tests retain metre units and actual sample spacings.
This empirical mixed residual/roughness penalty is not scale-free in height.

In the quadratic program x=(h,u,v), P=diag(2s² C'C,0,0),
q=(0,tau,1-tau); equality h+u-v=z; bounds u,v>=0.
An explicit experimental monotone option adds h(receiver)<=h(upstream).
No positive universal grade floor is imposed. Arbitrary specified fixed nodes
are equality controls; an unknown source endpoint is not automatically fixed.
Subtract a constant height origin to improve conditioning. C annihilates it.
The original mean-grade/height fitter remains the comparison baseline.

Remove curvature rows centered on confluences or explicitly marked significant
breaks. This preserves the ability to retain sharp changes; it does not identify
real waterfalls automatically. The paper explicitly cannot distinguish real
steps from correlated artifacts. Original source bed observations remain saved;
monotonic water surface must not be confused with monotonic bed elevation.

Qualification: analytic linear/unequal-step profiles, confluence, marked break,
outlier, cyclic and disconnected refusal, independent convex optimum and KKT
residuals. Then six current accepted GIS paths and known receiving course at
K=1,5,10 and tau=.5; tau=.25,.75 at K=5 tests bias sensitivity. These are
predeclared comparisons, not an automatic choice of physical calibration.
Report flat-run length, local corrections and changes in profile breaks.
No surrounding 2D terrain is smoothed or admitted by these tests. Complete
banks, onward receiving terrain, actual water/drainage and no-copy gates remain.
