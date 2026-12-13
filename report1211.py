from fastapi import FastAPI, Form, HTTPException
from pydantic import BaseModel

app = FastAPI()

products = [
    {"id": 1, "name": "키보드", "price": 35000, "stock": 10},
    {"id": 2, "name": "마우스", "price": 20000, "stock": 15},
    {"id": 3, "name": "모니터", "price": 250000, "stock": 5},
    {"id": 4, "name": "책상", "price": 150000, "stock": 3},
    {"id": 5, "name": "의자", "price": 80000, "stock": 8}
]

@app.get("/products")
def select_product_list(size: int | None = None):
    print("select_product_list called ~~~")
    if size is None:
        return {
            "count": len(products),
            "products": products,
        }
    elif size>0 and size<=len(products):
        return {
            "count": len(products[:size]),
            "products": products[:size],
        }
    elif size > len(products):
        return {
            "count": len(products),
            "products": products,
        }
    else:
        raise HTTPException(status_code=400, detail="잘못된 입력입니다.")

@app.get("/products/{product_id}")
def select_product_one(product_id: int):
    print("select_product_one called ~~~")
    for product in products:
        if product["id"] == product_id:
            return product

    raise HTTPException(status_code=404, detail="상품을 찾을 수 없습니다.")


class Product(BaseModel):
    name: str
    price: int
    stock: int

@app.post("/products", status_code=201)
def product_insert(x:Product):
    print("product_insert called ~~~")
    if x.name.strip() == "":
        raise HTTPException(status_code=400, detail="상품 이름은 빈 문자열 또는 공백일 수 없습니다.")
    elif x.price <= 0:
        raise HTTPException(status_code=400, detail="가격은 0보다 커야 합니다.")
    elif x.stock < 0:
        raise HTTPException(status_code=400, detail="재고는 0 이상이어야 합니다.")

    for product in products:
        if product["name"] == x.name:
            raise HTTPException(status_code=409, detail="동일한 이름의 상품은 중복 등록할 수 없습니다.")

    new_product = {
        "id": len(products) + 1,
        "name": x.name,
        "price": x.price,
        "stock": x.stock,
    }
    products.append(new_product)
    return new_product


@app.post("/orders")
def product_order(
    product_id: int = Form(),
    quantity: int = Form(),
    customer: str = Form()
):
    print("product_order called ~~~")
    if quantity < 1:
        raise HTTPException(status_code=400, detail="주문 수량은 1 이상이어야 합니다.")
    elif customer.strip() == "":
        raise HTTPException(status_code=400, detail="주문자 이름은 공백만 입력할 수 없습니다.")

    ordered_product = None
    for product in products:
        if product["id"] == product_id:
            ordered_product = product

    if ordered_product is None:
        raise HTTPException(status_code=404, detail="상품을 찾을 수 없습니다.")
    elif quantity > ordered_product["stock"]:
        raise HTTPException(status_code=400, detail="재고보다 많은 수량을 주문할 수 없습니다.")

    total_price = ordered_product["price"] * quantity
    ordered_product["stock"] -= quantity

    return {
        "message": "주문이 완료되었습니다.",
        "customer": customer,
        "product_id": ordered_product["id"],
        "product_name": ordered_product["name"],
        "quantity": quantity,
        "total_price": total_price,
        "remaining_stock": ordered_product["stock"],
    }
