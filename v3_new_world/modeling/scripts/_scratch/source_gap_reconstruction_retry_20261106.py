"""Execute the one prepared method correction under the existing bounded owner."""
import runpy
runpy.run_module('_s12_patchers.make_source_gap_reconstruction_r2',run_name='__main__')
runpy.run_module('_scratch.source_gap_reconstruction_20261106_r2',run_name='__main__')
