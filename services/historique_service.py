from sqlalchemy.orm import Session
from models.historique_model import HistoriqueModification
from datetime import datetime

def enregistrer_historique(db: Session, id_document: int, id_utilisateur: int, action: str):
    historique = HistoriqueModification(
        id_document = id_document, 
        id_utilisateur = id_utilisateur, 
        action = action, 
        date_action = datetime.utcnow())
    db.add(historique)
    db.commit()