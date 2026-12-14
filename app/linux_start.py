import sys
from pathlib import Path

app = Path(__file__).resolve().parent
sys.path[:0] = [str(app), str(app/'renderer')]
import play

try:
    play.main()
except KeyboardInterrupt:
    pass
