from typing import Tuple, Optional

class CoffeeOrder:

    def __init__(
        self,
        base: str,
        size: str,
        milk: str,
        syrups: Tuple[str, ...],
        sugar: int,
        iced: bool,
        price: float,
        description: str
    ) -> None:
        self.base: str = base
        self.size: str = size
        self.milk: str = milk
        self.syrups: Tuple[str, ...] = syrups
        self.sugar: int = sugar
        self.iced: bool = iced
        self.price: float = price
        self.description: str = description

    def __str__(self) -> str:
        return self.description or f"{self.size} {self.base} for {self.price:.2f}"

class CoffeeOrderBuilder:

    BASES: list[str] = ["espresso", "americano", "latte", "cappuccino"]
    SIZES: list[str] = ["small", "medium", "large"]
    MILKS: list[str] = ["none", "whole", "skim", "oat", "soy"]
    
    BASE_PRICES: dict[str, float] = {
        "espresso": 200.0,
        "americano": 250.0,
        "latte": 300.0,
        "cappuccino": 320.0
    }
    
    SIZE_MULTIPLIERS: dict[str, float] = {
        "small": 1.0,
        "medium": 1.2,
        "large": 1.4
    }
    
    MILK_PRICES: dict[str, float] = {
        "none": 0.0,
        "whole": 30.0,
        "skim": 30.0,
        "oat": 60.0,
        "soy": 50.0
    }
    
    SYRUP_PRICE: float = 40.0
    ICED_PRICE: float = 0.2
    MAX_SYRUPS: int = 4
    MAX_SUGAR: int = 5

    def __init__(self) -> None:
        self._base: Optional[str] = None
        self._size: Optional[str] = None
        self._milk: str = "none"
        self._syrups: set[str] = set()
        self._sugar: int = 0
        self._iced: bool = False

    def set_base(self, base: str) -> 'CoffeeOrderBuilder':
        if base not in self.BASES:
            raise ValueError(f"Invalid base: {base}. Must be one of {self.BASES}")
        self._base = base
        return self

    def set_size(self, size: str) -> 'CoffeeOrderBuilder':
        if size not in self.SIZES:
            raise ValueError(f"Invalid size: {size}. Must be one of {self.SIZES}")
        self._size = size
        return self

    def set_milk(self, milk: str) -> 'CoffeeOrderBuilder':
        if milk not in self.MILKS:
            raise ValueError(f"Invalid milk: {milk}. Must be one of {self.MILKS}")
        self._milk = milk
        return self

    def add_syrup(self, name: str) -> 'CoffeeOrderBuilder':
        if len(self._syrups) >= self.MAX_SYRUPS:
            raise ValueError(f"Maximum {self.MAX_SYRUPS} syrups allowed")
        self._syrups.add(name)
        return self

    def set_sugar(self, teaspoons: int) -> 'CoffeeOrderBuilder':
        if not (0 <= teaspoons <= self.MAX_SUGAR):
            raise ValueError(f"Sugar must be between 0 and {self.MAX_SUGAR}")
        self._sugar = teaspoons
        return self

    def set_iced(self, iced: bool = True) -> 'CoffeeOrderBuilder':
        self._iced = iced
        return self

    def clear_extras(self) -> 'CoffeeOrderBuilder':
        self._milk = "none"
        self._syrups.clear()
        self._sugar = 0
        self._iced = False
        return self

    def build(self) -> CoffeeOrder:
        if self._base is None:
            raise ValueError("Base is required")
        if self._size is None:
            raise ValueError("Size is required")
        
        base_price = self.BASE_PRICES[self._base]
        size_mult = self.SIZE_MULTIPLIERS[self._size]
        milk_price = self.MILK_PRICES[self._milk]
        syrup_price = len(self._syrups) * self.SYRUP_PRICE
        iced_price = self.ICED_PRICE if self._iced else 0.0
        price = (base_price * size_mult) + milk_price + syrup_price + iced_price
        
        desc_parts: list[str] = [f"{self._size} {self._base}"]
        if self._milk != "none":
            desc_parts.append(f"with {self._milk} milk")
        if self._syrups:
            syrup_list = " + ".join(sorted(self._syrups))
            desc_parts.append(f"+ {syrup_list}")
        if self._iced:
            desc_parts.append("(iced)")
        if self._sugar > 0:
            desc_parts.append(f"{self._sugar} tsp sugar")
        description = " ".join(desc_parts)
        
        return CoffeeOrder(
            base=self._base,
            size=self._size,
            milk=self._milk,
            syrups=tuple(sorted(self._syrups)),
            sugar=self._sugar,
            iced=self._iced,
            price=price,
            description=description
        )

if __name__ == "__main__":

    builder = CoffeeOrderBuilder()
    order1 = (builder
              .set_base("latte")
              .set_size("medium")
              .set_milk("oat")
              .add_syrup("vanilla")
              .add_syrup("caramel")
              .set_sugar(2)
              .set_iced(True)
              .build())
    assert order1.base == "latte", "Base mismatch"
    assert order1.size == "medium", "Size mismatch"
    assert order1.milk == "oat", "Milk mismatch"
    assert order1.syrups == ("caramel", "vanilla"), "Syrups mismatch"
    assert order1.sugar == 2, "Sugar mismatch"
    assert order1.iced is True, "Iced mismatch"
    assert order1.price == (300 * 1.2) + 60 + (2 * 40) + 0.2, "Price mismatch"
    assert "medium latte with oat milk + caramel + vanilla (iced) 2 tsp sugar" in str(order1), "Description mismatch"

    order2 = (builder
              .set_size("large")
              .set_milk("soy")
              .set_sugar(1)
              .build())
    assert order1.size == "medium", "Order1 should not change"
    assert order2.size == "large", "Order2 size mismatch"
    assert order2.milk == "soy", "Order2 milk mismatch"
    assert order2.price == (300 * 1.4) + 50 + (2 * 40) + 0.2, "Order2 price mismatch"

    try:
        CoffeeOrderBuilder().set_size("small").build()
    except ValueError as e:
        assert "Base is required" in str(e), "Missing base validation failed"
    else:
        assert False, "Should raise ValueError for missing base"
        
    try:
        CoffeeOrderBuilder().set_base("espresso").build()
    except ValueError as e:
        assert "Size is required" in str(e), "Missing size validation failed"
    else:
        assert False, "Should raise ValueError for missing size"

    try:
        builder.set_sugar(6)
    except ValueError as e:
        assert "Sugar must be between" in str(e), "Sugar limit validation failed"
    else:
        assert False, "Should raise ValueError for sugar > 5"

    test_builder = CoffeeOrderBuilder()
    test_builder.add_syrup("a")
    test_builder.add_syrup("b")
    test_builder.add_syrup("c")
    test_builder.add_syrup("d")
    try:
        test_builder.add_syrup("e")
    except ValueError as e:
        assert "Maximum 4 syrups" in str(e), "Syrup limit validation failed"
    else:
        assert False, "Should raise ValueError for >4 syrups"

    dup_builder = CoffeeOrderBuilder().set_base("americano").set_size("small")
    dup_builder.add_syrup("vanilla")
    dup_builder.add_syrup("vanilla")  # Ignored
    dup_order = dup_builder.build()
    assert len(dup_order.syrups) == 1, "Duplicate syrup should be ignored"
    assert dup_order.price == (250 * 1.0) + 0 + (1 * 40) + 0, "Price should not double for duplicate syrup"

    iced_builder = CoffeeOrderBuilder().set_base("espresso").set_size("small").set_iced(True)
    iced_order = iced_builder.build()
    assert iced_order.iced is True, "Iced not set"
    assert iced_order.price == (200 * 1.0) + 0 + 0 + 0.2, "Iced price not added"