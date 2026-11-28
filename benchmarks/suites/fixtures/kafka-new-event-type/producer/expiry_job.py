# Proposed new producer.
def expire_points(member_id, points, producer):
    producer.send("loyalty.events", key=member_id,
                  value={"type": "points_expired", "member_id": member_id, "points": points})
