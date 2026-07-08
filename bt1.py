from fastapi import FastAPI,HTTPException,status,Depends
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, Integer, String, Float,text
from sqlalchemy.orm import declarative_base, sessionmaker,Session


DATABASE_URL = "mysql+pymysql://root:dat31082007@localhost:3306/tit"

engine = create_engine(DATABASE_URL)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

        
Base = declarative_base()



class ProductModel(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String(50), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    price = Column(Float, nullable=False)

class ProductUpdate(BaseModel):
    name: str
    price: float
Base.metadata.create_all(bind = engine)
app = FastAPI()

@app.get("/test-connect")
def test_connect(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return {
            "status_code": status.HTTP_200_OK,
            "message": "Connected Successful!"
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )
    
@app.put("/products/{product_id}")
def update_product(product_id: int, product_update: ProductUpdate,db:Session = Depends(get_db)):
    product = db.query(ProductModel).filter(ProductModel.id == product_id).first()

    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Không tìm thấy sản phẩm"
        )
        
    product.name = product_update.name
    product.price = product_update.price
    db.commit()
    db.refresh(product)

    return {
        "message": "Product updated successfully",
        "data": {
            "id": product.id,
            "name": product.name,
            "price": product.price
        }
    }