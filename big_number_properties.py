import math

class BigNumberProperties:
    def __init__(self, n: int):
        self.n = n

    def change_number(self, new_n: int):
        self.n = new_n

    def get_number_last_digit(self) -> int:
        """Return the last digit of a number."""
        return self.n % 10

    def get_number_of_digits(self) -> int:
        """Return the number of digits in a number."""
        if self.n == 0:
            return 1
        count = 0
        temp_n = self.n
        while temp_n:
            temp_n //= 10
            count += 1
        return count

    def get_sum_of_digits(self) -> int:
        """Return the sum of the digits of a number."""
        return sum(int(digit) for digit in str(self.n))

    def get_number_of_even_digits(self) -> int:
        """Return the number of even digits in a number."""
        return sum(1 for digit in str(self.n) if int(digit) % 2 == 0)

    def get_number_of_odd_digits(self) -> int:
        """Return the number of odd digits in a number."""
        return sum(1 for digit in str(self.n) if int(digit) % 2 != 0)

    def get_sum_of_even_digits(self) -> int:
        """Return the sum of the even digits in a number."""
        return sum(int(digit) for digit in str(self.n) if int(digit) % 2 == 0)

    def get_sum_of_odd_digits(self) -> int:
        """Return the sum of the odd digits in a number."""
        return sum(int(digit) for digit in str(self.n) if int(digit) % 2 != 0)

    def get_most_frequent_digit(self) -> int:
        """Return the most frequent digit in a number."""
        digit_count = {}
        for digit in str(self.n):
            digit_count[digit] = digit_count.get(digit, 0) + 1
        max_count = max(digit_count.values(), default=0)
        most_frequent_digits = [int(digit) for digit, count in digit_count.items() if count == max_count]
        return min(most_frequent_digits) if most_frequent_digits else -1
    
    def get_least_frequent_digit(self) -> int:
        """Return the least frequent digit in a number."""
        digit_count = {}
        for digit in str(self.n):
            digit_count[digit] = digit_count.get(digit, 0) + 1
        min_count = min(digit_count.values(), default=0)
        least_frequent_digits = [int(digit) for digit, count in digit_count.items() if count == min_count]
        return min(least_frequent_digits) if least_frequent_digits else -1

    def get_product_of_digits(self) -> int:
        """Return the product of the digits of a number."""
        product = 1
        for digit in str(self.n):
            product *= int(digit)
        return product

    def get_product_of_even_digits(self) -> int:
        """Return the product of the even digits of a number."""
        product = 1
        has_even = False
        for digit in str(self.n):
            if int(digit) % 2 == 0:
                product *= int(digit)
                has_even = True
        return product if has_even else 0

    def get_product_of_odd_digits(self) -> int:
        """Return the product of the odd digits of a number."""
        product = 1
        has_odd = False
        for digit in str(self.n):
            if int(digit) % 2 != 0:
                product *= int(digit)
                has_odd = True
        return product if has_odd else 0

    def get_biggest_digit(self) -> int:
        """Return the biggest digit in a number."""
        digits = [int(digit) for digit in str(self.n)]
        return max(digits)

    def get_smallest_digit(self) -> int:
        """Return the smallest digit in a number."""
        digits = [int(digit) for digit in str(self.n)]
        return min(digits)

    def get_digital_root(self) -> int:
        """Return the digital root of a number."""
        n = self.n
        while n >= 10:
            n = sum(int(digit) for digit in str(n))
        return n

    def get_alternating_digits_sum(self) -> int:
        """Return the sum of the digits in a number, alternating between addition and subtraction."""
        total = 0
        for i, digit in enumerate(str(self.n)):
            if i % 2 == 0:
                total += int(digit)
            else:
                total -= int(digit)
        return total
    
    def is_palindrome(self) -> bool:
        """Check if a number is a palindrome."""
        s = str(self.n)
        return s == s[::-1]

    def get_number_of_zeros(self) -> int:
        """Return the number of zeros in a number."""
        return sum(1 for digit in str(self.n) if digit == '0')

    def get_number_of_ones(self) -> int:
        """Return the number of ones in a number."""
        return sum(1 for digit in str(self.n) if digit == '1')

    def get_number_of_twos(self) -> int:
        """Return the number of twos in a number."""
        return sum(1 for digit in str(self.n) if digit == '2')

    def get_number_of_threes(self) -> int:
        """Return the number of threes in a number."""
        return sum(1 for digit in str(self.n) if digit == '3')

    def get_number_of_fours(self) -> int:
        """Return the number of fours in a number."""
        return sum(1 for digit in str(self.n) if digit == '4')

    def get_number_of_fives(self) -> int:
        """Return the number of fives in a number."""
        return sum(1 for digit in str(self.n) if digit == '5')

    def get_number_of_sixes(self) -> int:
        """Return the number of sixes in a number."""
        return sum(1 for digit in str(self.n) if digit == '6')

    def get_number_of_sevens(self) -> int:
        """Return the number of sevens in a number."""
        return sum(1 for digit in str(self.n) if digit == '7')

    def get_number_of_eights(self) -> int:
        """Return the number of eights in a number."""
        return sum(1 for digit in str(self.n) if digit == '8')

    def get_number_of_nines(self) -> int:
        """Return the number of nines in a number."""
        return sum(1 for digit in str(self.n) if digit == '9')

    def get_sum_of_squares(self) -> int:
        """Return the sum of the squares of the digits in a number."""
        return sum(int(digit) ** 2 for digit in str(self.n))

    def get_sum_of_cubes(self) -> int:
        """Return the sum of the cubes of the digits in a number."""
        return sum(int(digit) ** 3 for digit in str(self.n))

    def get_simple_checksum(self) -> int:
        """Return a simple checksum of a number."""
        return sum(int(digit) for digit in str(self.n)) % 10

    def get_luhn_checksum(self) -> bool:
        """Return True if the number passes the Luhn algorithm, else False."""
        cardNo = str(self.n)
        nDigits = len(cardNo)
        nSum = 0
        isSecond = False
        
        for i in range(nDigits - 1, -1, -1):
            d = ord(cardNo[i]) - ord('0')
        
            if (isSecond == True):
                d = d * 2
    
            # We add two digits to handle
            # cases that make two digits after
            # doubling
            nSum += d // 10
            nSum += d % 10
    
            isSecond = not isSecond
        
        if (nSum % 10 == 0):
            return True
        else:
            return False

    def get_sum_of_digits_mod_three(self) -> int:
        """Return the sum of the digits of a number modulo 3."""
        return sum(int(digit) for digit in str(self.n)) % 3

    def get_bit_length(self) -> int:
        """Return the number of bits required to represent a number in binary."""
        return self.n.bit_length()

    def get_byte_length(self) -> int:
        """Return the number of bytes required to represent a number in memory."""
        return (self.n.bit_length() + 7) // 8

    def get_count_trailing_zeros(self) -> int:
        """Return the number of trailing zeros in the binary representation of a number."""
        return (self.n & -self.n).bit_length() - 1

    def get_hamming_weight(self) -> int:
        """Return the Hamming weight (number of 1 bits) of a number."""
        return bin(self.n).count('1')

    def get_number_of_zeros_in_binary(self) -> int:
        """Return the number of zeros in the binary representation of a number."""
        return self.get_bit_length() - self.get_hamming_weight()

    def get_latest_hex_digit(self) -> int:
        """Return the latest (least significant) hex digit of a number."""
        return self.n & 0xF

    def get_order_of_magnitude(self) -> int:
        """Return the order of magnitude of a number."""
        if self.n == 0:
            return 0
        return int(math.log10(abs(self.n)))

    def is_armstrong_number(self) -> bool:
        """Return True if the number is an Armstrong number, else False."""
        num_str = str(self.n)
        num_len = len(num_str)
        return sum(int(digit) ** num_len for digit in num_str) == self.n
    
    def is_prime(self) -> bool:
        """Return True if n is prime, False otherwise.
        Deterministic Miller–Rabin valid for testing n < 2^64.
        """
        if self.n < 2:
            return False
        # small primes
        small_primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
        if self.n in small_primes:
            return True
        if any(self.n % p == 0 for p in small_primes):
            return False
        
        # write n-1 as d * 2^s
        d, s = self.n - 1, 0
        while d % 2 == 0:
            d //= 2
            s += 1
        
        # Miller–Rabin test with bases sufficient for 64-bit safety
        def check(a):
            x = pow(a, d, self.n)
            if x == 1 or x == self.n - 1:
                return True
            for _ in range(s - 1):
                x = (x * x) % self.n
                if x == self.n - 1:
                    return True
            return False
        
        # According to research, these bases are enough for < 2^64
        for a in [2, 325, 9375, 28178, 450775, 9780504, 1795265022]:
            if a % self.n == 0:  # in case a == n
                return True
            if not check(a):
                return False
        return True

    def is_even(self) -> bool:
        """Return True if the number is even, False otherwise."""
        return self.get_number_last_digit() % 2 == 0

    def has_small_prime_factor(self) -> bool:
        """Return True if the number has a small prime factor (up to 1000), False otherwise."""
        small_primes = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151, 157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223, 227, 229, 233, 239, 241, 251, 257, 263, 269, 271, 277, 281, 283, 293, 307, 311, 313, 317, 331, 337, 347, 349, 353, 359, 367, 373, 379, 383, 389, 397, 401, 409, 419, 421, 431, 433, 439, 443, 449, 457, 461, 463, 467, 479, 487, 491, 499, 503, 509, 521, 523, 541, 547, 557, 563, 569, 571, 577, 587, 593, 599, 601, 607, 613, 617, 619, 631, 641, 643, 647, 653, 659, 661, 673, 677, 683, 691, 701, 709, 719, 727, 733, 739, 743, 751, 757, 761, 769, 773, 787, 797, 809, 811, 821, 823, 827, 829, 839, 853, 857, 859, 863, 877, 881, 883, 887, 907, 911, 919, 929, 937, 941, 947, 953, 967, 971, 977, 983, 991, 997]
        return any(self.n % p == 0 for p in small_primes)

    def get_properties(self) -> dict:
        """Return a dictionary of properties of the number."""
        return {
            "number": str(self.n),
            "is_even": int(self.is_even()),
            "last_digit": self.get_number_last_digit(),
            "number_of_digits": self.get_number_of_digits(),
            "sum_of_digits": self.get_sum_of_digits(),
            "number_of_even_digits": self.get_number_of_even_digits(),
            "number_of_odd_digits": self.get_number_of_odd_digits(),
            "sum_of_even_digits": self.get_sum_of_even_digits(),
            "sum_of_odd_digits": self.get_sum_of_odd_digits(),
            "most_frequent_digit": self.get_most_frequent_digit(),
            "least_frequent_digit": self.get_least_frequent_digit(),
            "product_of_digits": self.get_product_of_digits(),
            "product_of_even_digits": self.get_product_of_even_digits(),
            "product_of_odd_digits": self.get_product_of_odd_digits(),
            "biggest_digit": self.get_biggest_digit(),
            "smallest_digit": self.get_smallest_digit(),
            "digital_root": self.get_digital_root(),
            "alternating_digits_sum": self.get_alternating_digits_sum(),
            "is_palindrome": int(self.is_palindrome()),
            "number_of_zeros": self.get_number_of_zeros(),
            "number_of_ones": self.get_number_of_ones(),
            "number_of_twos": self.get_number_of_twos(),
            "number_of_threes": self.get_number_of_threes(),
            "number_of_fours": self.get_number_of_fours(),
            "number_of_fives": self.get_number_of_fives(),
            "number_of_sixes": self.get_number_of_sixes(),
            "number_of_sevens": self.get_number_of_sevens(),
            "number_of_eights": self.get_number_of_eights(),
            "number_of_nines": self.get_number_of_nines(),
            "sum_of_squares": self.get_sum_of_squares(),
            "sum_of_cubes": self.get_sum_of_cubes(),
            "simple_checksum": self.get_simple_checksum(),
            "luhn_checksum": int(self.get_luhn_checksum()),
            "sum_of_digits_mod_three": self.get_sum_of_digits_mod_three(),
            "bit_length": self.get_bit_length(),
            "byte_length": self.get_byte_length(),
            "trailing_zeros": self.get_count_trailing_zeros(),
            "hamming_weight": self.get_hamming_weight(),
            "number_of_zeros_in_binary": self.get_number_of_zeros_in_binary(),
            "latest_hex_digit": self.get_latest_hex_digit(),
            "order_of_magnitude": self.get_order_of_magnitude(),
            "is_armstrong": int(self.is_armstrong_number()),
            "has_small_prime_factor": int(self.has_small_prime_factor()),
            "is_prime": "PRIME" if self.is_prime() else "NOT PRIME"
        }
