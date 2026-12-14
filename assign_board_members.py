from repositories.manager_repository import ManagerRepository

repository = ManagerRepository()

try:
    results = repository.assign_all_board_members()

    print("\nYÖNETİM KURULU ATAMALARI TAMAMLANDI\n")

    for result in results:
        print(
            f"{result['club_name']}: "
            f"{result['board_count']} yönetim kurulu üyesi"
        )

except Exception as e:
    print("Atama yapılamadı:", e)