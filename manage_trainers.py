
from getpass import getpass
from auth import login
from staff import (
    create_trainer,
    list_trainers,
    set_trainer_status
)

print("=== ADMINISTRATION RUFFINX ===")

username = input("Identifiant admin : ")
password = getpass("Mot de passe : ")

admin = login(username, password, "admin")

if not admin:
    print("Connexion refusee.")
    raise SystemExit

while True:

    print("\n===== GESTION FORMATEURS =====")
    print("1. Ajouter un formateur")
    print("2. Afficher les formateurs")
    print("3. Activer / Desactiver un formateur")
    print("0. Quitter")

    choice = input("Votre choix : ")

    if choice == "1":

        name = input("Nom complet : ")
        user = input("Identifiant : ")
        pwd = getpass("Mot de passe : ")

        if create_trainer(admin, name, user, pwd):
            print("Formateur cree avec succes.")
        else:
            print("Creation impossible.")

    elif choice == "2":

        trainers = list_trainers(admin)

        for t in trainers:
            status = "Actif" if t[3] == 1 else "Inactif"

            print(
                f"ID: {t[0]} | {t[1]} | "
                f"{t[2]} | {status}"
            )

    elif choice == "3":

        trainer_id = int(input("ID du formateur : "))
        status = input("Activer ? (o/n) : ").lower()

        active = 1 if status == "o" else 0

        if set_trainer_status(admin, trainer_id, active):
            print("Statut modifie.")
        else:
            print("Modification impossible.")

    elif choice == "0":
        break

    else:
        print("Choix invalide.")
