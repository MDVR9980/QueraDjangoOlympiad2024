import threading
from typing import List
from queue import Queue


class MasterNode:
    def __init__(self, worker_count: int):
        self.worker_count = worker_count
        self.results_queue = Queue()

    def distribute_tasks(
        self, join_type: str, table1: List[List[str]], table2: List[List[str]], on: str
    ):
        on_index = self.find_on_index(table1, on)
        chunks = self.split_data(table1, table2)

        threads = []
        for chunk in chunks:
            worker = WorkerNode(self.results_queue)

            t = threading.Thread(
                target=worker.perform_task,
                args=(join_type, chunk[0], chunk[1], on_index),
            )
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        result = self.combine_results(table1, on_index)
        return result

    def split_data(self, table1: List[List[str]], table2: List[List[str]]):
        table1_data = table1[1:]
        table2_data = table2[1:]

        total_rows = len(table1_data)
        base_chunk_size = total_rows // self.worker_count
        remainder = total_rows % self.worker_count

        start = 0
        chunks = []
        for i in range(self.worker_count):
            if remainder:
                chunk_size = base_chunk_size + 1
                remainder -= 1
            else:
                chunk_size = base_chunk_size
            end = start + chunk_size
            chunk = table1_data[start:end]
            chunks.append((chunk, table2_data))
            start = end

        return chunks

    def find_on_index(self, table1: List[List[str]], on: str):
        headers = table1[0]
        return headers.index(on)

    def combine_results(self, table1, on):
        table1_data = table1[1:]
        table1_dict = {row[on]: row for row in table1_data}

        final_result = []
        while not self.results_queue.empty():
            result = self.results_queue.get()

            for row in result[:]:
                if row[0] is None:
                    key = row[1][on]
                    if key in table1_dict or row in final_result:
                        result.remove(row)

            final_result.extend(result)

        return final_result

    def start(
        self, join_type: str, table1: List[List[str]], table2: List[List[str]], on: str
    ):
        result = self.distribute_tasks(join_type, table1, table2, on)
        print("Join result:", result)
        return result


class WorkerNode:
    def __init__(self, results_queue: Queue):
        self.results_queue = results_queue

    def perform_task(self, join_type, table1_chunk, table2_chunk, on):
        if join_type == "inner":
            result = self.inner_join(table1_chunk, table2_chunk, on)
        elif join_type == "left":
            result = self.left_join(table1_chunk, table2_chunk, on)
        elif join_type == "right":
            result = self.right_join(table1_chunk, table2_chunk, on)
        elif join_type == "full":
            result = self.full_join(table1_chunk, table2_chunk, on)

        self.results_queue.put(result)

    def inner_join(
        self, table1_chunk: List[List[str]], table2_chunk: List[List[str]], on: int
    ):
        table2_dict = {}
        for row in table2_chunk:
            key = row[on]
            if key in table2_dict:
                table2_dict[key].append(row)
            else:
                table2_dict[key] = [row]

        result = []
        for row1 in table1_chunk:
            key = row1[on]
            if key in table2_dict:
                for row2 in table2_dict[key]:
                    result.append([row1, row2])

        return result

    def left_join(
        self, table1_chunk: List[List[str]], table2_chunk: List[List[str]], on: int
    ):
        table2_dict = {}
        for row in table2_chunk:
            key = row[on]
            if key in table2_dict:
                table2_dict[key].append(row)
            else:
                table2_dict[key] = [row]

        result = []
        for row1 in table1_chunk:
            key = row1[on]
            if key in table2_dict:
                for row2 in table2_dict[key]:
                    result.append([row1, row2])
            else:
                result.append([row1, None])

        return result

    def right_join(
        self, table1_chunk: List[List[str]], table2_chunk: List[List[str]], on: int
    ):
        table1_dict = {}
        for row1 in table1_chunk:
            key = row1[on]
            table1_dict[key] = row1

        result = []
        for row2 in table2_chunk:
            key = row2[on]
            if key in table1_dict:
                result.append([table1_dict[key], row2])
            else:
                result.append([None, row2])

        return result

    def full_join(
        self, table1_chunk: List[List[str]], table2_chunk: List[List[str]], on: int
    ):
        table1_dict = {row[on]: row for row in table1_chunk}
        table2_dict = {row[on]: row for row in table2_chunk}

        table1_set = set(table1_dict.keys())
        table2_set = set(table2_dict.keys())
        all_keys = table1_set.union(table2_set)

        result = []
        for key in all_keys:
            row1 = table1_dict.get(key, None)
            row2 = table2_dict.get(key, None)
            result.append([row1, row2])

        return result


def main():
    worker_count = 3
    master = MasterNode(worker_count)

    table1 = [["id", "name"], [1, "A"], [2, "B"], [3, "C"]]
    table2 = [["id", "dept"], [1, "HR"], [2, "Engineering"], [4, "Management"]]

    on = "id"
    join_type = "full"

    master.start(join_type, table1, table2, on)


if __name__ == "__main__":
    main()
