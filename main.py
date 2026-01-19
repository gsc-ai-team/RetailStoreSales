from urllib import response
from fastapi import FastAPI, Query
from supabase_client import supabase
from datetime import datetime
from collections import defaultdict

app = FastAPI()


def fetch_all_data(query_builder):
    all_data = []
    offset = 0
    page_size = 1000
    
    while True:
        response = query_builder(offset, offset + page_size - 1).execute()
        if not response.data:
            break
        all_data.extend(response.data)
        if len(response.data) < page_size:
            break
        offset += page_size
    
    return all_data

@app.get("/")
def root():
    return {"message": "Hello World"}

@app.get("/customers")
def get_customers():
    response = supabase.table("customers").select("*").execute()
    return response.data

@app.get("/customers/{cust_id}")
def get_customer(cust_id: int):
    try:
        response = supabase.table("customers").select("*").eq("cust_id", cust_id).execute()
        if not response.data:
            return {"error": f"Customer {cust_id} not found"}
        return response.data
    except Exception as e:
        return {"error": str(e)}
    



@app.get("/transactions")
def get_transactions():
    try:
        all_data = fetch_all_data(lambda offset, limit: supabase.table("Retail Store Sales").select("*").range(offset, limit))
        
        if not all_data:
            return {"message": "No data found"}
        
        return all_data
    except Exception as e:
        return {"error": str(e)}
    
@app.get("/transactions/{customer_id}")
def get_transactions_by_customer(customer_id: str):
    ids = [int(x) for x in customer_id.split(",") if x.strip()]
    try:
        all_data = fetch_all_data(lambda offset, limit: supabase.table("Retail Store Sales").select("*").in_("customer_id", ids).range(offset, limit))
        
        if not all_data:
            return {"message": "No data found"}
        
        return all_data
    except Exception as e:
        return {"error": str(e)}

@app.get("/transactions/{customer_id}/{location}")
def get_transactions_by_customer_location(customer_id: str, location: str):
    ids = [int(x) for x in customer_id.split(",") if x.strip()]
    try:
        all_data = fetch_all_data(lambda offset, limit: supabase.table("Retail Store Sales").select("*").in_("customer_id", ids).eq("location", location).range(offset, limit))
        
        if not all_data:
            return {"message": "No data found"}
        
        return all_data
    except Exception as e:
        return {"error": str(e)}

@app.get("/transactions/{customer_id}/{payment_method}")
def get_transactions_by_customer_payment(customer_id: str, payment_method: str):
    ids = [int(x) for x in customer_id.split(",") if x.strip()]
    try:
        all_data = fetch_all_data(lambda offset, limit: supabase.table("Retail Store Sales").select("*").in_("customer_id", ids).eq("payment_method", payment_method).range(offset, limit))
        
        if not all_data:
            return {"message": "No data found"}
        
        return all_data
    except Exception as e:
        return {"error": str(e)}
    

@app.get("/transactions/{customer_id}")
def get_transaction_filters(customer_id: str, location: str = None, payment_method: str = None, category: str = None, item: str = None, year: int = None):
    try:
        ids = [int(x) for x in customer_id.split(",") if x.strip()]
        
        def build_query(offset, limit):
            query = supabase.table("Retail Store Sales").select("*").in_("customer_id", ids)
            
            if location:
                query = query.eq("location", location)
            if payment_method:
                query = query.eq("payment_method", payment_method)
            if category:
                query = query.eq("category", category)
            if item:
                query = query.eq("item", item)
            if year:
                query = query.eq("year", year)
            
            return query.range(offset, limit)
        
        all_data = fetch_all_data(build_query)
        
        if not all_data:
            return {"message": "No data found"}
        
        return all_data
    except Exception as e:
        return {"error": str(e)}
    
