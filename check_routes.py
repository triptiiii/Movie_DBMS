from app import app

print("=== CHECKING FLASK ROUTES ===")
print("This script lists all registered routes in the Flask application")
print("\nRegistered routes:")

for rule in app.url_map.iter_rules():
    print(f"Route: {rule.rule}, Endpoint: {rule.endpoint}")
    
print("\nSpecifically checking for cancel_booking route:")
cancel_route_found = False
for rule in app.url_map.iter_rules():
    if 'cancel_booking' in rule.rule:
        print(f"✅ Found cancel_booking route: {rule.rule}, Endpoint: {rule.endpoint}")
        cancel_route_found = True

if not cancel_route_found:
    print("❌ cancel_booking route NOT found in registered routes!") 