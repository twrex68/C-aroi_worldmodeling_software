# Physical-model review — 2026-09-18

Native RF1/v6 data audited; registrations below are proposals, not adopted.

| Sheet | Fixed baseline IoU | Candidate IoU | Angle | Scale factor | Search boundary | Review |
|---|---:|---:|---:|---:|---|---|
| alturasia | 0.892 | 0.961 | 16 | 1.015 | False | [Before/after](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/refit_alturasia_20260918_01/alturasia_before_after.png>) |
| arisca_ulthwain | 0.827 | 0.940 | 0 | 1.035 | False | [Before/after](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/refit_arisca_ulthwain_20260918_01/arisca_ulthwain_before_after.png>) |
| ela_tarem | 0.878 | 0.949 | 0 | 1.030 | False | [Before/after](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/refit_ela_tarem_20260918_01/ela_tarem_before_after.png>) |
| kal_torith | 0.764 | 0.938 | 335.5 | 1.030 | False | [Before/after](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/refit_kal_torith_20260918_01/kal_torith_before_after.png>) |
| kal_ushar | 0.930 | 0.964 | -0.5 | 1.020 | False | [Before/after](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/refit_kal_ushar_20260918_01/kal_ushar_before_after.png>) |
| karas_guran | 0.788 | 0.938 | 30 | 1.045 | False | [Before/after](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/refit_karas_guran_20260918_02/karas_guran_before_after.png>) |
| kethara | 0.659 | 0.836 | 18 | 1.060 | True | [Before/after](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/refit_kethara_20260918_01/kethara_before_after.png>) |
| lp | 0.722 | 0.910 | 0 | 1.060 | True | [Before/after](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/refit_lp_20260918_01/lp_before_after.png>) |
| maris | 0.763 | 0.950 | 83 | 1.010 | False | [Before/after](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/refit_maris_20260918_02/maris_before_after.png>) |
| sironia | 0.828 | 0.965 | 49 | 1.010 | False | [Before/after](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/refit_sironia_20260918_02/sironia_before_after.png>) |

IoU is a pixel-overlap diagnostic, not physical area or proof of geographic correctness. Baselines use a fixed transform, so they differ from the defective pass-2 scores.

## Extraction and terrain review

All ten source/mask comparisons were visually inspected. Art and fields align at overview scale; fine stamp and sub-pixel coastal detail remain native-resolution review questions.

- alturasia: [source and extraction](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/alturasia_extraction_review.jpg>) · [approved v6 relief](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/alturasia_approved_v6_relief.jpg>)
- arisca_ulthwain: [source and extraction](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/arisca_ulthwain_extraction_review.jpg>) · [approved v6 relief](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/arisca_ulthwain_approved_v6_relief.jpg>)
- ela_tarem: [source and extraction](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/ela_tarem_extraction_review.jpg>) · [approved v6 relief](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/ela_tarem_approved_v6_relief.jpg>)
- kal_torith: [source and extraction](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/kal_torith_extraction_review.jpg>) · [approved v6 relief](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/kal_torith_approved_v6_relief.jpg>)
- kal_ushar: [source and extraction](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/kal_ushar_extraction_review.jpg>) · [approved v6 relief](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/kal_ushar_approved_v6_relief.jpg>)
- karas_guran: [source and extraction](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/karas_guran_extraction_review.jpg>) · [approved v6 relief](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/karas_guran_approved_v6_relief.jpg>)
- kethara: [source and extraction](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/kethara_extraction_review.jpg>) · [approved v6 relief](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/kethara_approved_v6_relief.jpg>)
- lp: [source and extraction](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/lp_extraction_review.jpg>) · [approved v6 relief](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/lp_approved_v6_relief.jpg>)
- maris: [source and extraction](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/maris_extraction_review.jpg>) · [approved v6 relief](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/maris_approved_v6_relief.jpg>)
- sironia: [source and extraction](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/sironia_extraction_review.jpg>) · [approved v6 relief](<C:/Users/Zakalwe/Documents/Claude/Projects/Cëaroi Worldbuilding/ChatGPT/physical_model/outputs/native_audit_20260918_01/sironia_approved_v6_relief.jpg>)

## Decisions before stitching

1. Kethara target omits offshore world components overlapped by the detailed sheet. Review labelled islands before assigning them or accepting a fit optimized against an incomplete target.
2. Candidates at search bounds are unresolved, not converged optima. All trials and transforms are retained.
3. LP finalizer has an abrupt polar cap inconsistent with the stated taper. The audit quantifies a counterfactual correction; current v6 remains untouched.
4. Adopted registrations affect physical scale/latitude. Check terrain dependencies before treating existing native elevations as correctly georeferenced under a refit.
5. Choose treatment of residual coastline differences after registration review; the prior choice 'refit first' did not yet authorize either map to replace the other.

No stitched topography, bathymetry or climate output has been produced at this gate.