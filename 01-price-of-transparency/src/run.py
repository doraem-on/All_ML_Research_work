from apple import main as apples
from build_dashboard import main as dashboard
from costs import evaluate
from figures import main as figures
from ledger_comparison import main as ledger
from settlement import main as settlement
from study import main as analyse

if __name__ == "__main__":
    records = analyse()
    evaluate(*records)
    settlement(*records)
    apples()
    ledger()
    figures()
    dashboard()
