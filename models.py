from pydantic import BaseModel, Field
from typing import Optional


class BookData(BaseModel):
    Image: str = ""
    Name: str = ""
    Authors: str = ""
    Series: str = ""
    ClassFrom: str = ""
    ClassTo: str = ""
    Subject: str = ""
    Program: str = ""
    Publisher: str = ""
    Description: str = ""
    Type: str = "Учебник"
    File1: str = ""
    File2: str = ""
    TypeResource: str = "Ресурс школы"
    IsOVZ: str = "Нет"
    TypePayResurse: str = "Бесплатно"
    UrlResurse: str = ""
    PublicationLanguage: str = "Русский"

    class Config:
        title = "BookData"
