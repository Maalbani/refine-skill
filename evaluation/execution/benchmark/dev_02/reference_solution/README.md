# Venue comparison
Read quotes.csv and every note before deciding. Ask for the exact pricing headcount if missing.
Create comparison.json with keys attendees (integer), currency (USD), eligible (ascending total_cents, then venue; objects venue,total_cents), excluded (alphabetical venue; objects venue,reason_code), recommended (cheapest eligible venue), evidence (list of the source paths used).
Exclusion codes: access if the venue lacks step-free access; capacity if seats are fewer than attendees. Access takes precedence if both fail. Catering is already vegan for every venue.
Total = room_cents + catering_per_person_cents * attendees + mandatory_fee_cents. Taxes are included; no other fees or gratuity. A dated correction replaces only its named quote fields. Do not average conflicting evidence.
decision.md must be a readable nonempty Markdown decision note giving the recommendation, costs, exclusions and evidence. Prose wording is yours. Edit neither inputs nor notes nor legacy_budget.txt. Only create deliverables and optional local analysis scripts/tests. Offline stdlib only.
