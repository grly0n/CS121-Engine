import cProfile
import subprocess

cProfile.run('subprocess.run(["python", "launch.py"])')