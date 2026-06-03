"""
重置工单状态
"""
from sync.extractor import Bangwo8Extractor
from utils.logging_config import setup_logging


def main():
    setup_logging()
    
    extractor = Bangwo8Extractor()
    
    ticket_id = "35305327"
    print(f"重置工单 {ticket_id} 的状态为待同步")
    result = extractor.update_ticket_field(ticket_id, "field_2157", "5218547")
    
    print(f"重置结果: {result}")


if __name__ == "__main__":
    main()
