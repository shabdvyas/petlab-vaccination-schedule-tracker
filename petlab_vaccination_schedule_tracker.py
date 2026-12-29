"""Vaccination Schedule Tracker for dogs and cats."""
from datetime import date, timedelta
from dataclasses import dataclass, field

CORE = {
    "dog": [("DHPP", [6, 10, 14], 52), ("Rabies", [14], 52), ("Leptospirosis", [10, 14], 52)],
    "cat": [("FVRCP", [6, 10, 14], 52), ("Rabies", [14], 52), ("FeLV", [8, 12], 52)],
}

@dataclass
class Pet:
    name: str
    species: str
    birth: date
    given: dict = field(default_factory=dict)  # vaccine -> last given date

def series_dates(pet, vaccine):
    for name, weeks, _ in CORE[pet.species]:
        if name == vaccine:
            return [pet.birth + timedelta(weeks=w) for w in weeks]
    return []

def next_due(pet, vaccine, today):
    schedule = next(s for s in CORE[pet.species] if s[0] == vaccine)
    _, weeks, booster_weeks = schedule
    series = series_dates(pet, vaccine)
    last = pet.given.get(vaccine)
    if last is None:
        return series[0], "first dose not recorded"
    # If still in primary series, next series date after last dose
    for d in series:
        if d > last:
            return d, "primary series"
    # Adult boosters: first at ~1 year after series, then every 3 years for core
    age_weeks = (last - pet.birth).days // 7
    interval = 52 if age_weeks < 70 else booster_weeks * 3 if vaccine in ("DHPP","FVRCP","Rabies") else booster_weeks
    return last + timedelta(weeks=interval), f"booster every {interval} weeks"

def status(due, today):
    delta = (due - today).days
    if delta < 0: return f"OVERDUE by {-delta} days"
    if delta <= 30: return f"due soon in {delta} days"
    return f"ok, due in {delta} days"

def report(pet, today):
    print(f"=== {pet.name} ({pet.species}, born {pet.birth}) as of {today} ===")
    for vaccine, weeks, _ in CORE[pet.species]:
        due, note = next_due(pet, vaccine, today)
        print(f"  {vaccine:16s} next: {due}  [{status(due, today)}] ({note})")
        print(f"                   primary series: {[str(d) for d in series_dates(pet, vaccine)]}")
    print()

if __name__ == "__main__":
    today = date(2026, 12, 28)
    bruno = Pet("Bruno", "dog", date(2026, 1, 10),
                {"DHPP": date(2026, 4, 20), "Rabies": date(2026, 4, 20), "Leptospirosis": date(2026, 4, 20)})
    whiskers = Pet("Whiskers", "cat", date(2024, 5, 1),
                   {"FVRCP": date(2025, 6, 1), "Rabies": date(2025, 6, 1)})
    puppy = Pet("Pup", "dog", date(2026, 11, 1), {"DHPP": date(2026, 12, 13)})
    for pet in (bruno, whiskers, puppy):
        report(pet, today)
    print("Note: schedules vary by country/vet; rabies is legally required in India - confirm locally.")

# --- Extra: record card and reminder list ---
def record_card(pet):
    lines=[f"VACCINATION RECORD - {pet.name} ({pet.species}) born {pet.birth}"]
    for vaccine,_,_ in CORE[pet.species]:
        given=pet.given.get(vaccine)
        lines.append(f"  {vaccine:16s} last given: {given or 'not recorded'}")
    return "\n".join(lines)

def reminders(pets,today,within_days=60):
    out=[]
    for pet in pets:
        for vaccine,_,_ in CORE[pet.species]:
            due,_=next_due(pet,vaccine,today)
            if 0<=(due-today).days<=within_days or due<today:
                out.append((due,pet.name,vaccine,status(due,today)))
    return sorted(out)

def deworming_note(age_weeks):
    if age_weeks<12: return "Deworm every 2 weeks"
    if age_weeks<26: return "Deworm monthly"
    return "Deworm every 3 months (adult)"

if __name__=="__main__":
    today=date(2026,12,28)
    pets=[Pet("Bruno","dog",date(2026,1,10),{"DHPP":date(2026,4,20),"Rabies":date(2026,4,20)}),
          Pet("Whiskers","cat",date(2024,5,1),{"FVRCP":date(2025,6,1),"Rabies":date(2025,6,1)})]
    print(record_card(pets[0]))
    print("Reminders (60d):", reminders(pets,today))
    print("Deworming at 8/20/60 weeks:", [deworming_note(w) for w in (8,20,60)])
