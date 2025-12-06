"""
Сравнительный анализ алгоритмов сортировки: Introsort vs Timsort
Курсовая работа по дисциплине "Алгоритмы и структуры данных"
"""

import math
import time
import random
import sys
from typing import List, Tuple, Dict
import matplotlib.pyplot as plt
import json
import tracemalloc
import psutil
import os

# ==================== КОНСТАНТЫ И НАСТРОЙКИ ====================

INSERTION_THRESHOLD = 16
MIN_MERGE = 32

# ==================== INTSROSORT РЕАЛИЗАЦИЯ ====================

class Introsort:
    """Реализация интроспективной сортировки"""
    
    @staticmethod
    def insertion_sort(arr: List[int], left: int, right: int) -> None:
        """Сортировка вставками для небольших подмассивов"""
        for i in range(left + 1, right + 1):
            key = arr[i]
            j = i - 1
            while j >= left and arr[j] > key:
                arr[j + 1] = arr[j]
                j -= 1
            arr[j + 1] = key

    @staticmethod
    def heapify(arr: List[int], start: int, end: int, root: int) -> None:
        """Вспомогательная функция для пирамидальной сортировки"""
        largest = root
        left = 2 * (root - start) + 1 + start
        right = 2 * (root - start) + 2 + start
        
        if left <= end and arr[left] > arr[largest]:
            largest = left
        if right <= end and arr[right] > arr[largest]:
            largest = right
        if largest != root:
            arr[root], arr[largest] = arr[largest], arr[root]
            Introsort.heapify(arr, start, end, largest)

    @staticmethod
    def heapsort(arr: List[int], start: int, end: int) -> None:
        """Пирамидальная сортировка на отрезке массива"""
        # Построение max-кучи
        for i in range((end - start) // 2 + start, start - 1, -1):
            Introsort.heapify(arr, start, end, i)
        
        # Извлечение элементов из кучи
        for i in range(end, start, -1):
            arr[start], arr[i] = arr[i], arr[start]
            Introsort.heapify(arr, start, i - 1, start)

    @staticmethod
    def median_of_three(arr: List[int], a: int, b: int, c: int) -> int:
        """Возвращает медиану трех элементов"""
        if arr[a] < arr[b]:
            return b if arr[b] < arr[c] else c if arr[a] < arr[c] else a
        else:
            return a if arr[a] < arr[c] else c if arr[b] < arr[c] else b

    @staticmethod
    def partition(arr: List[int], low: int, high: int, pivot: int) -> int:
        """Разбиение Хоара с заданным pivot"""
        arr[pivot], arr[high] = arr[high], arr[pivot]
        pivot_value = arr[high]
        
        i = low
        for j in range(low, high):
            if arr[j] <= pivot_value:
                arr[i], arr[j] = arr[j], arr[i]
                i += 1
        arr[i], arr[high] = arr[high], arr[i]
        return i

    @staticmethod
    def introsort_util(arr: List[int], low: int, high: int, depth_limit: int) -> None:
        """Вспомогательная рекурсивная функция для Introsort"""
        while high - low > INSERTION_THRESHOLD:
            if depth_limit == 0:
                Introsort.heapsort(arr, low, high)
                return
            
            depth_limit -= 1
            
            # Выбор pivot по медиане трех
            mid = (low + high) // 2
            pivot_index = Introsort.median_of_three(arr, low, mid, high)
            
            # Разбиение
            p = Introsort.partition(arr, low, high, pivot_index)
            
            # Рекурсия для меньшего подмассива, итерация для большего
            if p - low < high - p:
                Introsort.introsort_util(arr, low, p - 1, depth_limit)
                low = p + 1
            else:
                Introsort.introsort_util(arr, p + 1, high, depth_limit)
                high = p - 1
        
        # Финальная сортировка вставками
        Introsort.insertion_sort(arr, low, high)

    @staticmethod
    def sort(arr: List[int]) -> None:
        """Основная функция Introsort"""
        if len(arr) <= 1:
            return
        
        depth_limit = 2 * math.floor(math.log2(len(arr)))
        Introsort.introsort_util(arr, 0, len(arr) - 1, depth_limit)

# ==================== TIMSORT РЕАЛИЗАЦИЯ ====================

class Timsort:
    """Реализация алгоритма Timsort"""
    
    def __init__(self):
        self.min_merge = MIN_MERGE
    
    def calc_min_run(self, n: int) -> int:
        """Вычисление minrun"""
        r = 0
        while n >= self.min_merge:
            r |= n & 1
            n >>= 1
        return n + r
    
    def insertion_sort(self, arr: List[int], left: int, right: int) -> None:
        """Сортировка вставками для Timsort"""
        for i in range(left + 1, right + 1):
            j = i
            while j > left and arr[j] < arr[j - 1]:
                arr[j], arr[j - 1] = arr[j - 1], arr[j]
                j -= 1
    
    def merge(self, arr: List[int], l: int, m: int, r: int) -> None:
        """Слияние двух отсортированных подмассивов"""
        len1, len2 = m - l + 1, r - m
        left = arr[l:m + 1]
        right = arr[m + 1:r + 1]
        
        i = j = 0
        k = l
        
        while i < len1 and j < len2:
            if left[i] <= right[j]:  # Стабильное сравнение
                arr[k] = left[i]
                i += 1
            else:
                arr[k] = right[j]
                j += 1
            k += 1
        
        while i < len1:
            arr[k] = left[i]
            i += 1
            k += 1
        
        while j < len2:
            arr[k] = right[j]
            j += 1
            k += 1
    
    def sort(self, arr: List[int]) -> None:
        """Основная функция Timsort"""
        n = len(arr)
        if n <= 1:
            return
            
        min_run = self.calc_min_run(n)
        
        # Сортировка отдельных подмассивов размера min_run
        for start in range(0, n, min_run):
            end = min(start + min_run - 1, n - 1)
            self.insertion_sort(arr, start, end)
        
        # Слияние отсортированных подмассивов
        size = min_run
        while size < n:
            for left in range(0, n, 2 * size):
                mid = min(n - 1, left + size - 1)
                right = min((left + 2 * size - 1), (n - 1))
                
                if mid < right:
                    self.merge(arr, left, mid, right)
            
            size = 2 * size

# ==================== ТЕСТИРОВАНИЕ И СРАВНЕНИЕ ====================

class SortingTester:
    """Класс для тестирования и сравнения алгоритмов сортировки"""
    
    def __init__(self):
        def built_in_sorted_inplace(arr):
            sorted_arr = sorted(arr)
            arr.clear()
            arr.extend(sorted_arr)

        self.algorithms = {
            "Introsort": Introsort.sort,
            "Timsort": Timsort().sort,
            "Built-in sorted": built_in_sorted_inplace
        }
    
    def generate_test_data(self, size: int, data_type: str) -> List[int]:
        """Генерация тестовых данных различных типов"""
        if data_type == "random":
            return [random.randint(0, size * 10) for _ in range(size)]
        elif data_type == "sorted":
            return list(range(size))
        elif data_type == "reverse_sorted":
            return list(range(size, 0, -1))
        elif data_type == "partially_sorted":
            arr = list(range(size))
            # Перемешиваем 5% элементов
            for _ in range(size // 20):
                i, j = random.randint(0, size-1), random.randint(0, size-1)
                arr[i], arr[j] = arr[j], arr[i]
            return arr
        elif data_type == "many_duplicates":
            return [random.randint(0, 10) for _ in range(size)]
        else:
            raise ValueError(f"Unknown data type: {data_type}")
    
    def get_memory_usage(self) -> float:
        """Получение текущего использования памяти процессом в байтах"""
        process = psutil.Process(os.getpid())
        return process.memory_info().rss
    
    def test_algorithm(self, algorithm_func, arr: List[int]) -> Tuple[float, bool, float]:
        """Тестирование алгоритма на одном массиве с измерением памяти"""
        test_arr = arr.copy()
        
        # Измерение памяти до выполнения
        memory_before = self.get_memory_usage()
        
        # Проверка корректности сортировки
        try:
            start_time = time.perf_counter()
            algorithm_func(test_arr)
            end_time = time.perf_counter()
            
            # Измерение памяти после выполнения
            memory_after = self.get_memory_usage()
            memory_used = memory_after - memory_before
            
            # Проверка что массив отсортирован корректно
            is_sorted = all(test_arr[i] <= test_arr[i+1] for i in range(len(test_arr)-1))
            return end_time - start_time, is_sorted, memory_used
        except Exception as e:
            print(f"Ошибка при выполнении алгоритма: {e}")
            return float('inf'), False, 0.0
    
    def run_comprehensive_tests(self, sizes: List[int] = None, 
                              data_types: List[str] = None,
                              num_tests: int = 10) -> Dict:
        """Запуск комплексного тестирования алгоритмов с измерением памяти"""
        if sizes is None:
            sizes = [100, 1000, 5000, 10000, 50000]
        if data_types is None:
            data_types = ["random", "sorted", "reverse_sorted", "partially_sorted", "many_duplicates"]
        
        results = {}
        
        print("🚀 Запуск сравнительного анализа алгоритмов сортировки...")
        print("=" * 60)
        
        for data_type in data_types:
            results[data_type] = {}
            print(f"\n📊 Тестирование на данных типа: {data_type}")
            print("-" * 40)
            
            for size in sizes:
                print(f"   Размер массива: {size}")
                results[data_type][size] = {}
                
                # Генерируем наборы данных для усреднения
                total_times = {name: 0.0 for name in self.algorithms}
                total_memory = {name: 0.0 for name in self.algorithms}
                success_count = {name: 0 for name in self.algorithms}
                
                for test_num in range(num_tests):
                    test_data = self.generate_test_data(size, data_type)
                    
                    for algo_name, algo_func in self.algorithms.items():
                        time_taken, is_sorted, memory_used = self.test_algorithm(algo_func, test_data)
                        total_times[algo_name] += time_taken
                        total_memory[algo_name] += memory_used
                        if is_sorted:
                            success_count[algo_name] += 1
                
                # Усредняем результаты и вычисляем успешность
                for algo_name in self.algorithms:
                    avg_time = total_times[algo_name] / num_tests
                    avg_memory = total_memory[algo_name] / num_tests
                    success_rate = (success_count[algo_name] / num_tests) * 100
                    results[data_type][size][algo_name] = {
                        'time': avg_time,
                        'memory': avg_memory,
                        'success_rate': success_rate
                    }
                    
                    # Форматируем вывод памяти в читаемом виде
                    if avg_memory < 1024:
                        memory_str = f"{avg_memory:.2f} Б"
                    elif avg_memory < 1024 * 1024:
                        memory_str = f"{avg_memory/1024:.2f} КБ"
                    else:
                        memory_str = f"{avg_memory/(1024*1024):.2f} МБ"
                    
                    print(f"     {algo_name}: {avg_time:.6f} сек, {memory_str} ({success_rate:.0f}% успех)")
        
        print("\n✅ Тестирование завершено!")
        return results
    
    def plot_time_results(self, results: Dict, data_type: str = "random"):
        """Построение графиков времени выполнения"""
        if data_type not in results:
            print(f"Тип данных '{data_type}' не найден в результатах")
            return
        
        sizes = sorted(results[data_type].keys())
        algorithms = list(self.algorithms.keys())
        
        plt.figure(figsize=(12, 8))
        
        for algo in algorithms:
            times = [results[data_type][size][algo]['time'] for size in sizes]
            plt.plot(sizes, times, marker='o', label=algo, linewidth=2)
        
        plt.xlabel('Размер массива')
        plt.ylabel('Время выполнения (секунды)')
        plt.title(f'Сравнение времени выполнения алгоритмов ({data_type} данные)')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.xscale('log')
        plt.yscale('log')
        plt.tight_layout()
        
        # Сохранение графика
        filename = f"sorting_time_comparison_{data_type}.png"
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        print(f"📈 График времени сохранен как: {filename}")
        plt.show()
    
    def plot_memory_results(self, results: Dict, data_type: str = "random"):
        """Построение графиков использования памяти"""
        if data_type not in results:
            print(f"Тип данных '{data_type}' не найден в результатах")
            return
        
        sizes = sorted(results[data_type].keys())
        algorithms = list(self.algorithms.keys())
        
        plt.figure(figsize=(12, 8))
        
        for algo in algorithms:
            memory_usage = [results[data_type][size][algo]['memory'] / (1024 * 1024) for size in sizes]  # в МБ
            plt.plot(sizes, memory_usage, marker='s', label=algo, linewidth=2)
        
        plt.xlabel('Размер массива')
        plt.ylabel('Использование памяти (МБ)')
        plt.title(f'Сравнение использования памяти алгоритмами ({data_type} данные)')
        plt.legend()
        plt.grid(True, alpha=0.3)
        plt.xscale('log')
        plt.yscale('log')
        plt.tight_layout()
        
        # Сохранение графика
        filename = f"sorting_memory_comparison_{data_type}.png"
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        print(f"📊 График памяти сохранен как: {filename}")
        plt.show()
    
    def save_results_to_json(self, results: Dict, filename: str = "sorting_results.json"):
        """Сохранение результатов в JSON файл"""
        # Конвертируем numpy float в обычный float для JSON
        def convert_floats(obj):
            if isinstance(obj, float):
                return round(obj, 6)
            elif isinstance(obj, dict):
                return {k: convert_floats(v) for k, v in obj.items()}
            elif isinstance(obj, list):
                return [convert_floats(i) for i in obj]
            else:
                return obj
        
        results_serializable = convert_floats(results)
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(results_serializable, f, indent=2, ensure_ascii=False)
        
        print(f"💾 Результаты сохранены в: {filename}")
    
    def print_memory_analysis(self, results: Dict):
        """Анализ и вывод использования памяти"""
        print("\n📊 АНАЛИЗ ИСПОЛЬЗОВАНИЯ ПАМЯТИ:")
        print("=" * 50)
        
        data_type = "random"  # Анализируем на случайных данных
        if data_type not in results:
            return
        
        sizes = [1000, 10000, 50000]
        
        for size in sizes:
            if size not in results[data_type]:
                continue
                
            print(f"\nРазмер массива: {size}")
            print("-" * 30)
            
            for algo in self.algorithms:
                if algo in results[data_type][size]:
                    memory_kb = results[data_type][size][algo]['memory'] / 1024
                    print(f"  {algo}: {memory_kb:.2f} КБ")
            
            # Сравнительный анализ
            if "Introsort" in results[data_type][size] and "Timsort" in results[data_type][size]:
                intro_mem = results[data_type][size]["Introsort"]['memory']
                tim_mem = results[data_type][size]["Timsort"]['memory']
                
                if intro_mem > 0:
                    ratio = tim_mem / intro_mem
                    print(f"  Отношение Timsort/Introsort: {ratio:.2f}x")

# ==================== ЗАПУСК ПРОГРАММЫ ====================

def main():
    """Основная функция для запуска тестирования"""
    tester = SortingTester()
    
    # Параметры тестирования
    sizes = [100, 1000, 5000, 10000, 50000, 100000]
    data_types = ["random", "sorted", "reverse_sorted", "partially_sorted", "many_duplicates"]
    
    print("🔍 Сравнительный анализ Introsort и Timsort")
    print("=" * 50)
    
    # Запуск тестов
    results = tester.run_comprehensive_tests(sizes, data_types, num_tests=5)
    
    # Сохранение результатов
    tester.save_results_to_json(results)
    
    # Построение графиков времени выполнения
    for data_type in ["random", "sorted", "partially_sorted"]:
        tester.plot_time_results(results, data_type)
    
    # Построение графиков использования памяти
    for data_type in ["random", "sorted", "partially_sorted"]:
        tester.plot_memory_results(results, data_type)
    
    # Анализ памяти
    tester.print_memory_analysis(results)
    
    # Вывод кратких выводов
    print("\n📋 КРАТКИЕ ВЫВОДЫ:")
    print("=" * 40)
    
    random_10k = results["random"][10000]
    
    print("На случайных данных (10000 элементов):")
    for algo, data in random_10k.items():
        memory_mb = data['memory'] / (1024 * 1024)
        print(f"  {algo}: {data['time']:.6f} сек, {memory_mb:.4f} МБ")

if __name__ == "__main__":
    main()
