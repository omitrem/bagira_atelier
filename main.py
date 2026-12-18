from fastapi import FastAPI, HTTPException, Request
from fastapi.exception_handlers import http_exception_handler
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import select
from starlette.exceptions import HTTPException as StarletteHTTPException
from content import ARTICLES, CONTACTS_INFO, FAQ_ITEMS
from database.data import init_db
from database.db_sessions import Session
from database.service import Service
from workday_api import get_work_statuses

init_db()

app = FastAPI()
templates = Jinja2Templates(directory='templates')
app.mount('/static', StaticFiles(directory='static'), name='static')


@app.get('/', response_class=HTMLResponse)
def index(request: Request):
    return templates.TemplateResponse(
        request=request,
        name='index.html',
        context={
            'title': 'Ателье Багира',
            'city': 'Краснокамск',
            'address': 'проспект Маяковского, 20, цокольный этаж',
        },
    )


@app.get('/services', response_class=HTMLResponse)
def services_page(request: Request):
    session = Session()
    try:
        services = session.scalars(select(Service).order_by(Service.id)).all()
    finally:
        session.close()
    return templates.TemplateResponse(
        request=request,
        name='services.html',
        context={'services': services},
    )


@app.get('/faq', response_class=HTMLResponse)
def faq_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name='faq.html',
        context={'faq_items': FAQ_ITEMS},
    )


@app.get('/articles', response_class=HTMLResponse)
def articles_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name='articles.html',
        context={'articles': ARTICLES},
    )


@app.get('/articles/{article_id}', response_class=HTMLResponse)
def article_detail(request: Request, article_id: int):
    article = None
    for item in ARTICLES:
        if item['id'] == article_id:
            article = item
            break
    if article is None:
        raise HTTPException(status_code=404)
    return templates.TemplateResponse(
        request=request,
        name='article_detail.html',
        context={'article': article},
    )


@app.get('/contacts', response_class=HTMLResponse)
def contacts_page(request: Request):
    return templates.TemplateResponse(
        request=request,
        name='contacts.html',
        context={
            'contacts': CONTACTS_INFO,
            'work_status': get_work_statuses(),
        },
    )


@app.get('/home')
def home_redirect(request: Request):
    return RedirectResponse(request.url_for('index'), status_code=307)


@app.get('/ping')
def ping():
    return {'status': 'ok', 'atelier': 'Багира'}


@app.exception_handler(StarletteHTTPException)
async def handle_error(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        return templates.TemplateResponse(
            request=request,
            name='404.html',
            context={},
            status_code=404,
        )
    return await http_exception_handler(request, exc)


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='127.0.0.1', port=8080)
