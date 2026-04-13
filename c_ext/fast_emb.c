#include <Python.h>
#include <numpy/arrayobject.h>
#include <math.h>

static PyObject* fast_norm(PyObject* self, PyObject* args) {
    PyArrayObject* arr;
    if (!PyArg_ParseTuple(args, "O!", &PyArray_Type, &arr)) return NULL;

    npy_float32* data = (npy_float32*)PyArray_DATA(arr);
    npy_intp size = PyArray_SIZE(arr);
    float sum = 0.0f;

    for (npy_intp i = 0; i < size; i++) {
        sum += data[i] * data[i];
    }
    float norm = sqrt(sum);
    for (npy_intp i = 0; i < size; i++) {
        data[i] /= norm;
    }
    Py_RETURN_NONE;
}

static PyMethodDef FastEmbMethods[] = {
    {"fast_norm", fast_norm, METH_VARARGS, "Fast L2 normalize"},
    {NULL, NULL, 0, NULL}
};

static struct PyModuleDef fastembmodule = {
    PyModuleDef_HEAD_INIT,
    "fast_emb",
    NULL,
    -1,
    FastEmbMethods
};

PyMODINIT_FUNC PyInit_fast_emb(void) {
    import_array();
    return PyModule_Create(&fastembmodule);
}