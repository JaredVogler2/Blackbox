"""Independent REST consumer; only synthetic results. No API key required."""
import argparse
import httpx

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--base",default="https://blackbox-roan-zeta.vercel.app")
    p.add_argument("--metric",default="labor.rework.actual_hours")
    p.add_argument("--grain",default="aircraft")
    a=p.parse_args()
    with httpx.Client(base_url=a.base,timeout=20) as client:
        t=client.get("/v1/truths/"+a.metric);t.raise_for_status()
        contract=t.json()
        assert contract["status"]=="published_demo"
        r=client.post("/v1/semantic/query",json={"metric":a.metric,"grain":a.grain,"limit":100});r.raise_for_status()
        data=r.json()
        assert data["version"]==contract["version"]
        print(contract["definition"])
        for row in data["rows"]:print(row["member"],row["value"],data["unit"])
        if data["truncated"]:print("Partial result; not a global ranking.")
if __name__=="__main__":main()
