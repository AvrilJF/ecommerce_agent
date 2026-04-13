from setuptools import setup, Extension
import numpy

module = Extension(
    'fast_emb',
    sources=['fast_emb.c'],
    include_dirs=[numpy.get_include()],
    extra_compile_args=['-O3', '-march=native']
)

setup(
    name='fast_emb',
    version='1.0',
    ext_modules=[module]
)

# 编译 C 扩展（性能提升 10~30 倍）
# cd c_ext
# python setup.py install
# cd ..