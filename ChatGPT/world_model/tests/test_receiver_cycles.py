from array import array
from collections import deque
import random
import unittest

from world_model.contracts import ContractError
from world_model.receiver_cycles import compact_receivers,check_global_cycles


class GlobalCycleTests(unittest.TestCase):
    def check(self,values):
        receiver = compact_receivers([(0,values)],total_cells=len(values),endpoint_sentinels=(-3,-2,-1),max_receiver_bytes=len(values)*4)
        return check_global_cycles(receiver,max_state_bytes=len(values),max_cycle_examples=2)

    def test_nonlocal_edges_sea_terminal_and_outside(self):
        self.assertTrue(self.check([5,-1,-3,4,-2,1])["global_acyclicity_verified"])

    def test_self_loop_long_cycle_and_feeding_chain(self):
        qa = self.check([1,2,1,3,0,5,-1])
        self.assertEqual((qa["cycle_components"],qa["cyclic_nodes"]),(3,4))
        self.assertEqual(len(qa["examples"]),2)
        self.assertFalse(qa["global_acyclicity_verified"])

    def test_deep_path_requires_no_recursive_or_growing_path_stack(self):
        qa = self.check(list(range(1,20000))+[-1])
        self.assertTrue(qa["passed"])
        cycle = self.check(list(range(1,100))+[0])
        self.assertEqual(cycle["examples"][0]["length"],100)
        self.assertTrue(cycle["examples"][0]["truncated"])
        self.assertEqual(len(cycle["examples"][0]["first_nodes"]),32)

    def test_seeded_graphs_agree_with_independent_kahn_elimination(self):
        rng = random.Random(9137)
        for size in (1,7,29,71):
            for _ in range(10):
                receivers = [rng.randrange(-3,size) for _ in range(size)]
                indegree = [0]*size
                for r in receivers:
                    if r>=0:
                        indegree[r]+=1
                queue = deque(i for i,d in enumerate(indegree) if not d)
                seen = 0
                while queue:
                    i = queue.popleft()
                    seen+=1
                    r = receivers[i]
                    if r>=0:
                        indegree[r]-=1
                        if indegree[r]==0:
                            queue.append(r)
                self.assertEqual(self.check(receivers)["passed"],seen==size)

    def test_invalid_values_streams_and_storage_budgets_refused(self):
        for values in ([1,3,-1],[True,-1,-2],[-4,-1,-2]):
            with self.assertRaises(ContractError):
                self.check(values)
        for chunks,cap in (([(1,[0,-1])],8),([(0,[0])],8),([(0,[0,-1])],7)):
            with self.assertRaises(ContractError):
                compact_receivers(chunks,total_cells=2,endpoint_sentinels=(-3,-2,-1),max_receiver_bytes=cap)
        with self.assertRaises(ContractError):
            check_global_cycles(array("i",[-1]*3),max_state_bytes=2,max_cycle_examples=1)
