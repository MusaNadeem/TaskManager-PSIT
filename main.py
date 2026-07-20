from typing import List, Optional 
import dotenv
import os
from supabase import Client, create_client
from fastapi import FastAPI
from pydantic import BaseModel
import uuid

dotenv.load_dotenv()
SUPABASE_URL = os.environ.get("NEXT_PUBLIC_SUPABASE_URL")
SUPABASE_KEY = os.environ.get("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY")


supabase = create_client(SUPABASE_URL,SUPABASE_KEY)

class Task(BaseModel):
    id:str
    title:str
    description:str
    completed:bool


class TaskCreate(BaseModel):
    title:str
    description:str

app = FastAPI()

@app.get('/')
async def healthCheck():
    return {"message": "all good"}

@app.get('/tasks')
async def getTasks():
    response = supabase.table('tasks').select('*').execute()
    all_tasks = response.data
    return all_tasks

@app.post('/tasks')
async def createTask(task: TaskCreate):
    response = supabase.table('tasks').insert({
        'title': task.title,
        'description': task.description,
    }).execute()

    return response.data[0]

@app.get('/tasks/{task}')
async def getTask(id:str):
    response = supabase.table('tasks').select('*').eq('id', id).execute()
    return response.data[0]

@app.put('/tasks/{id}')
async def editTask(id:str, task:TaskCreate):
    response = supabase.table('tasks').update({
        'title': task.title,
        'description': task.description
    }).eq('id', id).execute()
    
    return response.data[0]

@app.patch('/tasks/{id}')
async def updateStatus(id:str):
    response = supabase.table('tasks').update({
        "completed": 'True'
    }).eq('id', id).execute()
    return response.data[0]

@app.delete('/tasks/{id}')
async def deleteTask(id:str):
    response = supabase.table('tasks').delete().eq('id',id).execute()
    return  response.data[0]

@app.get('/search')
async def searchTitle(key:str):
    response = supabase.table('tasks').select('*').ilike('title', f"%{key}%").execute()
    return response.data

@app.get('/stats')
async def getStats():
    countResponse = supabase.table('tasks').select('*', count='exact').limit(0).execute()
    totalCount = countResponse.count
    
    completedResponse = supabase.table('tasks').select('*',count='exact').eq('completed', True).limit(0).execute()
    completedCount = completedResponse.count
    
    pendingResponse = supabase.table('tasks').select('*', count='exact').eq('completed', False).limit(0).execute()
    pendingCount = pendingResponse.count
    return {
        "total": totalCount,
        "completed": completedCount,
        "pending": pendingCount
    }


@app.delete('/tasks/clear/completed')
async def clearCompleted():
    response = supabase.table('tasks').delete().eq('completed', True).execute()
    return response