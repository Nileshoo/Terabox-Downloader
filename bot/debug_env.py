import sys
import os

print("Python Executable:", sys.executable)
print("Current Working Directory:", os.getcwd())
print("System Path:", sys.path)

try:
    import pymongo
    print("Pymongo Version:", pymongo.__version__)
    print("Pymongo Location:", pymongo.__file__)
except ImportError as e:
    print("Error importing pymongo:", e)

try:
    import database
    print("Database module found:", database.__file__)
except ImportError as e:
    print("Error importing database:", e)
