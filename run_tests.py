import subprocess, sys, os
os.chdir(os.path.dirname(__file__))
result = subprocess.run(
    [sys.executable, "-m", "pytest", "tests/", "-v", "--tb=short"],
    capture_output=True, text=True
)
print(result.stdout)
if result.stderr:
    print("STDERR:", result.stderr[:3000])
sys.exit(result.returncode)
