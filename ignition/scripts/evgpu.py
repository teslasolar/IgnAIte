"""
eVGPU Module - CPU-based operations using Java ThreadPoolExecutor
Provides matrix operations and parallel compute capabilities on CPU
"""

from java.util.concurrent import ThreadPoolExecutor, Callable, TimeUnit
from java.lang import Runtime


class MatrixCallable(Callable):
    """Callable for parallel matrix multiplication"""

    def __init__(self, a, b, row_start, row_end, result):
        self.a = a
        self.b = b
        self.row_start = row_start
        self.row_end = row_end
        self.result = result

    def call(self):
        """Compute matrix multiplication for assigned rows"""
        n = len(self.a)
        m = len(self.b[0])
        k = len(self.b)

        for i in range(self.row_start, self.row_end):
            for j in range(m):
                sum_val = 0
                for l in range(k):
                    sum_val += self.a[i][l] * self.b[l][j]
                self.result[i][j] = sum_val
        return True


class eVGPU:
    """CPU-based parallel operations engine"""

    def __init__(self, num_threads=None):
        """
        Initialize eVGPU with thread pool

        Args:
            num_threads: Number of threads (default: CPU cores)
        """
        if num_threads is None:
            num_threads = Runtime.getRuntime().availableProcessors()

        self.num_threads = num_threads
        self.executor = ThreadPoolExecutor.newFixedThreadPool(num_threads)
        self._init_tag_queue()

    def _init_tag_queue(self):
        """Initialize operation queue in tags"""
        try:
            queue_path = "[default]KONOMI/eVGPU/Ops"
            system.tag.writeBlocking([queue_path], [0])
        except:
            pass

    def matmul(self, a, b):
        """
        Parallel matrix multiplication

        Args:
            a: Matrix A (list of lists)
            b: Matrix B (list of lists)

        Returns:
            Result matrix C where C = A × B
        """
        if not a or not b:
            return []

        if len(a[0]) != len(b):
            raise ValueError("Matrix dimensions incompatible for multiplication")

        n = len(a)
        m = len(b[0])

        # Initialize result matrix
        result = [[0 for _ in range(m)] for _ in range(n)]

        # Divide work among threads
        rows_per_thread = max(1, n / self.num_threads)
        futures = []

        for i in range(self.num_threads):
            row_start = i * rows_per_thread
            row_end = min((i + 1) * rows_per_thread, n)

            if row_start >= n:
                break

            callable_task = MatrixCallable(a, b, row_start, row_end, result)
            future = self.executor.submit(callable_task)
            futures.append(future)

        # Wait for all tasks to complete
        for future in futures:
            future.get()

        self._log_operation("matmul", {"size": "%dx%d" % (n, m)})
        return result

    def vector_add(self, a, b):
        """
        Parallel vector addition

        Args:
            a: Vector A
            b: Vector B

        Returns:
            Result vector C where C = A + B
        """
        if len(a) != len(b):
            raise ValueError("Vector dimensions must match")

        result = [0] * len(a)

        # Simple parallel addition
        class AddCallable(Callable):
            def __init__(self, idx, val_a, val_b):
                self.idx = idx
                self.val_a = val_a
                self.val_b = val_b

            def call(self):
                result[self.idx] = self.val_a + self.val_b
                return True

        futures = []
        for i in range(len(a)):
            future = self.executor.submit(AddCallable(i, a[i], b[i]))
            futures.append(future)

        for future in futures:
            future.get()

        self._log_operation("vector_add", {"size": len(a)})
        return result

    def apply_function(self, data, func):
        """
        Apply function to data in parallel

        Args:
            data: List of data items
            func: Function to apply (must be thread-safe)

        Returns:
            List of results
        """
        result = [None] * len(data)

        class ApplyCallable(Callable):
            def __init__(self, idx, item):
                self.idx = idx
                self.item = item

            def call(self):
                result[self.idx] = func(self.item)
                return True

        futures = []
        for i, item in enumerate(data):
            future = self.executor.submit(ApplyCallable(i, item))
            futures.append(future)

        for future in futures:
            future.get()

        self._log_operation("apply_function", {"size": len(data)})
        return result

    def _log_operation(self, op_type, metadata):
        """Log operation to tag queue"""
        try:
            queue_path = "[default]KONOMI/eVGPU/Ops"
            current = system.tag.readBlocking([queue_path])[0].value
            system.tag.writeBlocking([queue_path], [current + 1])
        except:
            pass

    def shutdown(self):
        """Gracefully shutdown the executor"""
        self.executor.shutdown()
        try:
            self.executor.awaitTermination(30, TimeUnit.SECONDS)
        except:
            self.executor.shutdownNow()

    def get_stats(self):
        """Get operation statistics"""
        try:
            queue_path = "[default]KONOMI/eVGPU/Ops"
            ops_count = system.tag.readBlocking([queue_path])[0].value
            return {
                "threads": self.num_threads,
                "operations": ops_count,
                "status": "running"
            }
        except:
            return {
                "threads": self.num_threads,
                "operations": 0,
                "status": "running"
            }


# Global instance
_evgpu_instance = None


def get_evgpu():
    """Get or create global eVGPU instance"""
    global _evgpu_instance
    if _evgpu_instance is None:
        _evgpu_instance = eVGPU()
    return _evgpu_instance


def matmul(a, b):
    """Convenience function for matrix multiplication"""
    return get_evgpu().matmul(a, b)


def vector_add(a, b):
    """Convenience function for vector addition"""
    return get_evgpu().vector_add(a, b)
