# Current release.
@app.get("/checkout/address")
def address_form():
    return render("address.html", fields=["line1", "postcode"])

@app.post("/checkout/confirm")
def confirm(form):
    order = create_order(form["line1"], form["postcode"])
    return redirect(f"/orders/{order.id}")
