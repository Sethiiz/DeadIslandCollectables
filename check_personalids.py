from src.save_parser import find_steam_path, find_save_path, load_save, parse_save


def main():
    steam_path = find_steam_path()
    if steam_path is None:
        print("ERRO: Steam nao encontrado. Verifique a instalacao.")
        return

    save_path = find_save_path(steam_path)
    if save_path is None:
        print("ERRO: Save de Dead Island DE nao encontrado.")
        return

    print(f"Save encontrado: {save_path}\n")

    try:
        data = load_save(save_path)
        report = parse_save(data)
    except ValueError as e:
        print(f"ERRO: {e}")
        return

    print(f"Personal IDs coletados: {report.collected_count}/{report.total}")
    print(f"Faltando: {report.missing_count}/{report.total}")
    print()

    print("=" * 58)
    print("  FALTANDO POR AREA")
    print("=" * 58)
    for area in report.areas:
        if area.complete:
            print(f"  {area.name:<26} COMPLETO ({area.total}/{area.total})")
        else:
            got  = area.total - len(area.missing)
            nums = ", ".join(f"#{n}" for n in area.missing)
            print(f"  {area.name:<26} {got}/{area.total} — faltando: {nums}")

    print()
    print("=" * 58)
    print("  COLETADOS POR AREA")
    print("=" * 58)
    for area in report.areas:
        if area.collected:
            nums = ", ".join(f"#{n}" for n in area.collected)
            print(f"  {area.name:<26} {nums}")
        else:
            print(f"  {area.name:<26} (nenhum)")


if __name__ == "__main__":
    main()
    input("\nPressione Enter para fechar...")
