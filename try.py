import enchant

d = enchant.Dict("en_US")  # Correct method
print(d.check("hello"))  # Should return True
