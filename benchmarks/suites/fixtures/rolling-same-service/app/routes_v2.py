# Proposed release.
@app.get("/checkout/address")
def address_form():
    token = verify_address_service.issue_token()
    return render("address.html", fields=["line1", "postcode"], address_token=token)

@app.post("/checkout/confirm")
def confirm(form):
    if not verify_address_service.check(form["address_token"]):
        return error(400, "address not verified")
    order = create_order(form["line1"], form["postcode"])
    return redirect(f"/orders/{order.id}")
