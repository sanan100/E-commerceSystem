import uuid
from datetime import datetime

def unikalID():
    return uuid.uuid4().hex[:8]
def createAt():
    return datetime.now().isoformat()