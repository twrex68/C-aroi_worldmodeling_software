import unittest

from world_model.contracts import ContractError
from world_model.routing_validation import validate_sparse_indices, validate_receiver_stream, analyze_subgraph


class RoutingTests(unittest.TestCase):
    def indices(self, chunks, **changes):
        kw = dict(total_cells=15,expected_count=4,max_bitmap_bytes=2,max_index_bytes=32)
        kw.update(changes)
        return validate_sparse_indices(chunks,**kw)

    def test_non_square_unsorted_unique_indices_and_optional_order(self):
        self.assertEqual(list(self.indices([(0,[14,0]),(2,[8,3])])),[14,0,8,3])
        with self.assertRaises(ContractError):
            self.indices([(0,[14,0,8,3])],require_increasing=True)
        self.assertEqual(list(self.indices([],expected_count=0)),[])

    def test_duplicate_range_type_budget_and_incomplete_indices_refused(self):
        for chunks in ([(0,[1,1,3,4])],[(0,[1,2,3,15])],[(0,[True,2,3,4])],[(1,[1,2,3,4])],[(0,[1,2,3])]):
            with self.assertRaises(ContractError):
                self.indices(chunks)
        for changes in ({"max_bitmap_bytes":1},{"max_index_bytes":31}):
            with self.assertRaises(ContractError):
                self.indices([(0,[1,2,3,4])],**changes)

    def receiver(self, chunks, domain=bytes((1,1,0,1,1,1)), **changes):
        kw = dict(outside_sentinel=-3,sea_sentinel=-1,terminal_sentinel=-2,selected_cells=(0,1,3,4,5),max_selected_cells=6)
        kw.update(changes)
        return validate_receiver_stream(chunks,domain,**kw)

    def test_nonlocal_receivers_and_distinct_endpoints(self):
        qa, saved = self.receiver([(0,[5,-1,-3]),(3,[-2,3,1])])
        self.assertTrue(qa["passed"])
        self.assertEqual(qa["counts"]["outside"],1)
        self.assertEqual(saved,{0:5,1:-1,3:-2,4:3,5:1})
        graph = analyze_subgraph(saved,bytes((1,1,0,1,1,1)),sea_sentinel=-1,terminal_sentinel=-2,max_nodes=6)
        self.assertEqual(graph["path_resolution_counts"],dict(sea=3,terminal=2,cycle=0,unresolved_boundary=0))
        self.assertFalse(graph["global_acyclicity_verified"])

    def test_invalid_edges_are_failed_diagnostics(self):
        qa, _ = self.receiver([(0,[0,2,4,6,-3,-4])])
        self.assertFalse(qa["passed"])
        self.assertEqual([qa["counts"][key] for key in ("self_loops","target_outside_domain","invalid_outside","out_of_range","invalid_inside")],[1,1,1,1,2])

    def test_window_cycles_and_boundary_paths_are_not_global_success(self):
        domain = bytes((1,)*8)
        result = analyze_subgraph({0:1,1:2,2:1,3:4,4:7,5:-1,6:-2},domain,sea_sentinel=-1,terminal_sentinel=-2,max_nodes=8)
        self.assertEqual(result["cycles"],[[1,2]])
        self.assertEqual(result["path_resolution_counts"],dict(sea=1,terminal=1,cycle=3,unresolved_boundary=2))
        self.assertFalse(result["complete_path_closure"])
        self.assertFalse(result["internal_cycle_free"])

    def test_bad_stream_sentinels_mask_and_window_budget_refused(self):
        for chunks, changes in (([(0,[1])],{}), ([(1,[1,-1,-3,-2,3,1])],{}), ([],{"sea_sentinel":-3}),([], {"max_selected_cells":2})):
            with self.assertRaises(ContractError):
                self.receiver(chunks,**changes)
        with self.assertRaises(ContractError):
            self.receiver([],domain=bytes((0,2)))
        with self.assertRaises(ContractError):
            analyze_subgraph({0:7},bytes((1,0)),sea_sentinel=-1,terminal_sentinel=-2,max_nodes=2)

