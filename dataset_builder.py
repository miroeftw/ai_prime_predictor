import math
from big_number_properties import BigNumberProperties
from typing import List, Dict, Union, Set
import random
import pandas as pd

class DatasetBuilder:
    """
    Build a dataset of big integers and their features (using BigNumberProperties).

    number_of_entries: desired size of dataset (exact).
    max_size_of_number: maximum number of decimal digits for generated numbers.
                        Generated numbers have lengths in [1, max_size_of_number].
    prime_fraction: fraction of entries that should be prime (0..1). Default 0.4.
    max_prime_attempts: safety guard to avoid infinite loops when primes are rare.
    """
    def __init__(
        self,
        number_of_entries: int,
        max_size_of_number: int,
        prime_fraction: float = 0.3,
        max_prime_attempts: int = 500_000
    ):
        assert number_of_entries > 0
        assert max_size_of_number >= 1
        assert 0.0 <= prime_fraction <= 1.0

        self.number_of_entries = number_of_entries
        self.max_size_of_number = max_size_of_number
        self.prime_fraction = prime_fraction
        self.max_prime_attempts = max_prime_attempts

        self.dataset = self.build_dataset()

    @staticmethod
    def _random_decimal_with_length(length: int) -> int:
        """Generate a random positive integer with exactly `length` decimal digits.
        Augment the probability of last digit being odd.
        """
        assert length >= 2

        # first digit 1..9 to avoid leading zeros
        digits = [str(random.randint(1, 9))]
        for _ in range(length - 2):
            digits.append(str(random.randint(0, 9)))
        # last digit with possible parity constraint
        l = random.randint(0, 9)
        if l % 2 == 0 or l % 5 == 0:
            l = random.randint(0, 9)
        if l % 2 == 0 or l % 5 == 0:
            digits.append(str(random.randint(0, 9)))
        else:
            digits.append(str(l))

        return int(''.join(digits))

    def generate_random_big_number(self) -> int:
        """
        Generate a number with random length L in [1, max_size_of_number].
        """
        L = random.randint(2, self.max_size_of_number)
        return self._random_decimal_with_length(L)
    
    def _generate_unique(self, used: Set[int], force_odd: bool = False) -> int:
        """Generate a unique number not in used (uses a loop; collision unlikely)."""
        tries = 0
        while True:
            n = self.generate_random_big_number()
            if force_odd and n % 2 == 0:
                n -= 1  # Force odd
            if n not in used:
                return n
            tries += 1
            if tries > 10000:
                # fallback: try with a different length/or raise
                raise RuntimeError("Too many collisions while generating unique numbers — adjust size or distribution.")
    
    def build_dataset(self) -> List[Dict[str, Union[int, str, bool]]]:
        """Return a list of feature dicts (exactly number_of_entries in length)."""
        dataset: List[Dict[str, Union[int, str, bool]]] = []
        used: Set[int] = set()

        # target number of primes
        target_primes = math.ceil(self.prime_fraction * self.number_of_entries)

        # Safety note:
        # - For large max_size_of_number (many digits) primes become very rare and finding
        #   `target_primes` may take extremely long. If that's the case, either reduce
        #   the digit size or reduce prime_fraction.
        primes_found = 0
        attempts = 0

        # 1) Generate primes first (up to target_primes)
        while primes_found < target_primes:
            if attempts > self.max_prime_attempts:
                raise RuntimeError(
                    f"Stopped after {attempts} attempts. Couldn't find {target_primes} primes. "
                    "Reduce max_size_of_number or prime_fraction."
                )
            attempts += 1
            # Prefer odd numbers when searching primes to halve the search space
            n = self._generate_unique(used, force_odd=True)
            bp = BigNumberProperties(n)
            # WARNING: BigNumberProperties.is_prime is deterministic only up to 2^64.
            # For larger numbers you should use a probabilistic MR with more bases or use sympy.
            if bp.is_prime():
                used.add(n)
                dataset.append(bp.get_properties())
                primes_found += 1

        # 2) Fill remaining slots with random (non-necessarily prime) unique numbers
        while len(dataset) < self.number_of_entries:
            n = self._generate_unique(used)
            used.add(n)
            bp = BigNumberProperties(n)
            dataset.append(bp.get_properties())

        # Shuffle so primes are not all at the beginning
        random.shuffle(dataset)
        return dataset

    def save_to_csv(self, filename: str):
        df = pd.DataFrame(self.dataset)
        df.to_csv(filename, index=False)