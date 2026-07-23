import os

import numpy
from setuptools import Extension, setup
from setuptools.command.build_ext import build_ext as _build_ext


class BuildExtWithoutCython(_build_ext):
    \"\"\"Use pre-compiled .cpp files directly instead of requiring Cython.\"\"\"
    pass


NUMPY_INCLUDE = numpy.get_include()


setup(
    cmdclass={\"build_ext\": BuildExtWithoutCython},
    ext_modules=[
        Extension(
            \"qlib.data._libs.rolling\",
            [\"qlib/data/_libs/rolling.cpp\"],
            language=\"c++\",
            include_dirs=[NUMPY_INCLUDE],
        ),
        Extension(
            \"qlib.data._libs.expanding\",
            [\"qlib/data/_libs/expanding.cpp\"],
            language=\"c++\",
            include_dirs=[NUMPY_INCLUDE],
        ),
    ],
)
