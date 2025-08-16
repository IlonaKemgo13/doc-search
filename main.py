from fastapi import FastAPI
from database import engine, SessionLocal
from sqlalchemy.orm import Session
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from models.user_model import User
from models.poste_model import Poste
from models.categorie_model import Categorie
from models.document_model import Document
from models.tag_model import Tag
from models.document_tag_model import DocumentTag
from models.permission_model import Permission
from models.utilisateur_doc_permission import UtilisateurDocPermission
from models.historique_model import HistoriqueModification
from models.notification_model import Notification
from routes import auth_route, poste_route, dashboard_route, document_route, categorie_route, change_password, user_routes, notification_route,procedure_route


app=FastAPI(root_path="/", redirect_slashes=True)

origins = ["http://localhost:5173", "http://127.0.0.1:5173",]

app.add_middleware(
    CORSMiddleware,
    allow_origins = origins,
    allow_credentials = True,
    allow_methods = ["*"],
    allow_headers = ["*"],
    
    expose_headers = ["Content-Disposition"]
)


def init_models():
    User.metadata.create_all(bind=engine)
    Poste.metadata.create_all(bind=engine)
    Categorie.metadata.create_all(bind=engine)
    Document.metadata.create_all(bind=engine)
    Tag.metadata.create_all(bind=engine)
    DocumentTag.metadata.create_all(bind=engine)
    Permission.metadata.create_all(bind=engine)
    UtilisateurDocPermission.metadata.create_all(bind=engine)
    HistoriqueModification.metadata.create_all(bind=engine)
    Notification.metadata.create_all(bind=engine)


def seed_permissions(db: Session):
    default_permissions = ["view", "download", "edit", "delete"]
    for perm in default_permissions:
        exists = db.query(Permission).filter_by(nom_permission=perm).first()
        if not exists:
            db.add(Permission(nom_permission=perm))
    db.commit()
    
@app.on_event("startup")
def startup_event():
    init_models()
    db= SessionLocal()
    seed_permissions(db)
    db.close()
    
    
app.include_router(auth_route.router)
app.include_router(poste_route.router)
app.include_router(dashboard_route.router)
app.include_router(document_route.router)
app.include_router(categorie_route.router)
app.include_router(change_password.router)
app.include_router(user_routes.router)
app.include_router(notification_route.router)
app.include_router(procedure_route.router)

app.mount("/uploaded_docs", StaticFiles(directory="uploaded_docs"), name="uploaded_docs")



