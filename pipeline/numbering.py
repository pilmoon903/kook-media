"""Display number = order of publication (001 손이 맵다, 002 죽은 자식, 003 = topic 061 ...),
not the topic-list number. Read from content/schedule.json `post_no`."""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def post_no(no):
    for x in json.load(open(os.path.join(ROOT, "content", "schedule.json"))):
        if x["no"] == no: return x["post_no"]
    return no
