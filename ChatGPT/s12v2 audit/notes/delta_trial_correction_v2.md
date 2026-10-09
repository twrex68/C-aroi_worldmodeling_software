# Delta trial class correction

The first delta trial returned no eligible apex on either window. Inspection found a coding mistake in this audit helper: class 10 was called plain, but production l3_plains_stage_v6.py:107–108 defines rift = 10, margin = 11 and plain = 12. Version 1 produced no candidate height array and made no terrain edits. Its code, design and empty result are retained as the failed attempt.

Version 2 changes the eligible set to plain 12 and margin 11, leaving the Riftlands protected. It uses a new output directory and otherwise preserves the fixed test design. The corrected numeric class mapping supersedes the description in delta_derivation_v1.md. The reproducible patcher is code/make_delta_v2.py.
