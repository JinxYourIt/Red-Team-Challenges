"""Shared memory layout used by the bounded overflow simulation."""
import ctypes


BUFFER_SIZE = 16
FLAG_SIZE = 8


class TrainingFrame(ctypes.Structure):
    """Small, bounded memory frame used by the buffer overflow simulation."""
    _fields_ = [
        ("input_buffer", ctypes.c_char * BUFFER_SIZE),
        ("access_flag", ctypes.c_char * FLAG_SIZE),
    ]