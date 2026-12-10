#!/usr/bin/python3

# Manages file paths
import pathlib
import sys

sys.dont_write_bytecode = True # Prevent the bytecodes for the resources directory from being cached
# Add to the system path the "resources" directory relative to the script that was run
resources_path = pathlib.Path(__file__).resolve().parent.parent  / 'resources'
sys.path.append( str(resources_path) )

import test_suite_520
import repo_test

def main():
    tester = test_suite_520.build_test_suite_520("project", max_repo_files = 400)
    # IP directory rules:
    tester.add_Makefile_rule("sim_top", [], [])
    tester.add_Makefile_rule("gen_bit", [], ["project.bit"])
    tester.run_tests()

if __name__ == "__main__":
    main()

