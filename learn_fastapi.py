from enum import Enum
from fastapi import FastAPI, Query, Path, Body, Cookie, Header
from pydantic import BaseModel, Field, HttpUrl
from typing import Annotated, Literal
from uuid import UUID
from datetime import datetime, time, timedelta

app = FastAPI()

class CommonHeaders(BaseModel):
    host: str
    save_data: bool
    if_modified_since: str | None = None
    traceparent: str | None = None
    x_tag: list[str] = []

@app.get("/pydantic_header/")
async def read_items(headers: Annotated[CommonHeaders, Header()]):
    return headers

class Cookies(BaseModel):
    session_id: str
    fatebook_tracker: str | None = None
    googall_tracker: str | None = None

@app.get('/pydantic_cookie/')
async def read_items(cookies: Annotated[Cookies, Cookie()]):
    return cookies


@app.get('/cookie/')
async def read_times(ads_id: Annotated[str | None, Cookie()] = None):
    return {"ads_id": ads_id}

@app.get('/header/')
async def read_times(user_agent: Annotated[str | None, Header()] = None):
    return {"User-Agent": user_agent}


class Image(BaseModel):
    url: HttpUrl
    name: str

@app.post('/images/multiple')
async def create_multiple_images(images: list[Image]):
    return images

@app.post('/index-weights/')
async def create_index_weights(weights: dict[int, float]):
    return weights


class Item(BaseModel):
    name: str
    description: str | None = Field(default = None, title = "The description of the Item", max_length = 300)
    price: float = Field(gt = 0, description = "The price must be greater than zero")
    tax: float | None = None
    tags: set[str] = set()
    image: list[Image] | None = None

    model_config = {
        "json_schema_extras": {
            "examples": [
                {
                    "name": "Hannington",
                    "description": "Too creative",
                    "price": 78.9,
                    "tax": 10.0,
                }
            ]
        }
    }

class FilterParams(BaseModel):
    limit: int = Field(100, gt=0, le=100)
    offset: int = Field(0, ge=0)
    order_by: Literal["created_at", "update_at"] = "created_at"
    tags: list[str] = []

# @app.get("/items/")
# async def read_items(filter_query: Annotated[FilterParams, Query()]):
#     return filter_query

# @app.post("/items/")
# async def create_item(item: Item):
#     item_dict = item.model_dump()
#     if item.tax is not None:
#         price_with_tax = item.price + item.tax
#         item_dict.update({"price_with_tax": price_with_tax})
#     return item_dict

# @app.get("/items/")
# async def read_items(q: Annotated[str | None, Query(min_length=3, max_length=50)] = None):
#     results = {"items": [{"item_id": "Foo"}, {"item_id": "Bar"}]}
#     if q:
#         results.update({"q": q})
#     return results

# @app.get('/items/{item_id}')
# async def read_items(
#     item_id: Annotated[int, Path(title="The ID of the item to get", gt = 1, le = 400)], 
#     q: str | None = None,
#     size: Annotated[float | None, Query(gt=0, lt=10.5)] = None,
# ):
#     results = {"item_id": item_id}
#     if q:
#         results.update({"q": q})
#     if size: 
#         results.update({"size": size})
#     return results

# class User(BaseModel):
#     Username: str
#     fullname: str | None = None

# @app.put('/itemss/{item_id}')
# async def updated_item(
#     item_id: int, 
#     items: Annotated[
#         Item, 
#         Body(
#             examples = [
#                 {
#                     "name": "Hannington",
#                     "description": "Too creative",
#                     "price": 78.9,
#                     "tax": 10.0,
#                 }
#             ]
#         )
#         ], 
#     user: User, 
#     importance: Annotated[int, Body(Embed = True)]
     
#     ):
#     result = {"item_id": item_id, "items": items, "Users": user, "importance": importance}
#     return result

# @app.put('items/{item_id}')
# async def read_items(
#     item_id: UUID,
#     start_datetime: Annotated[datetime, Body()],
#     end_datetime: Annotated[datetime, Body()],
#     process_after: Annotated[timedelta, Body()],
#     repeat_at: Annotated[time | None, Body()] = None,
# ):
#     start_process = start_datetime + process_after
#     duration = end_datetime - start_process
#     return {
#         "item_id": item_id,
#         "start_datetime": start_datetime,
#         "end_datetime": end_datetime,
#         "process_after": process_after,
#         "repeat_at": repeat_at,
#         "start_process": start_process,
#         "duration": duration,
#     }

# class ModelName(str, Enum):
#     alexnet = 'alexnet'
#     resnet = 'resnet'
#     lenet = 'lenet'

# @app.get('/')
# async def root():
#     return {'message': 'Hello World'}

# @app.get('/items/{item_id}/users/{user_id}')
# async def read_item(item_id: int, user_id: int, q: str | None = None, short: bool = False):
#     item = {'item_id': item_id, 'owner_id': user_id}
#     if q:
#         item.update({'q': q})

#     if not short:
#         item.update(
#             {"description": "This is an amazing item that has a long description"}
#         )
#     return item

# @app.get('/users/me')
# async def read_user_me():
#     return {'user_id': 'current_user'}

# @app.get('/users/{user_id}')
# async def read_user(user_id: str):
#     return {'user_id': user_id}

# @app.get('/models/{model_name}')
# async def get_model(model_name: ModelName):
#     if model_name is ModelName.alexnet:
#         return {'model_name': model_name, 'message': 'Deep Learning FTW!'}
    
#     if model_name.value == 'lenet':
#         return {'model_name': model_name, 'message': 'LeCNN all the images'}
    
#     return {'model_name': model_name, 'message': 'Have some residuals'}

# @app.get('/files/{file_path:path}')
# async def read_file(file_path: str):
#     return {'file_path': file_path}
    

# fake_items_db = [{"item_name": "foo"}, {"item_name": "Bars"}, {"item_name": "Baz"}]

# @app.get('/items/')
# async def read_items(skip: int = 0, limit: int = 10):
#     return fake_items_db[skip: skip + limit]