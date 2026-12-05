"""Demonstração do laboratório 01 da D4: uma função tipada, uma linha "resultado:"."""


def main() -> None:
    from ams.baseline import EstadoDaFrota, decidir

    leitura = {
        "Type": "M",
        "Air temperature [K]": 298.1,
        "Process temperature [K]": 308.6,
        "Rotational speed [rpm]": 1551.0,
        "Torque [Nm]": 42.8,
        "Tool wear [min]": 108.0,
    }
    print(f"resultado: decisão da linha de base = {decidir(leitura, EstadoDaFrota())}")


if __name__ == "__main__":
    main()
