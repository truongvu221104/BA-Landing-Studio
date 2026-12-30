"""Compatibility entry point for the isolated QA runner."""
import runpy

if __name__ == '__main__':
    runpy.run_module('scripts.run_qa', run_name='__main__')
