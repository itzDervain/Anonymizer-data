import logging
import sys
from pathlib import Path
from core.pipeline import DataGuardPipeline
from core.exceptions import DataAnonymizerError
from data_handlers.format_detector import FormatDetector
from data_handlers.metadata_handler import MetadataHandler
from data_handlers.data_validator import DataValidator

from detection.sensitive_detector import SensitiveDetector
from protection.protection_policy import ProtectionPolicy
from protection.tokenizer import Tokenizer
from security.token_vault import TokenVault
from security.key_manager import KeyManager
from sessions.session_manager import SessionManager
from restoration.restoration_engine import RestorationEngine
from validation.file_recognizer import FileRecognizer
from validation.restoration_validator import RestorationValidator


class DataAnonymizerCLI:

    def __init__(self):
        self.pipeline = self.initialize_pipeline()

    def initialize_pipeline(self):
        format_detector = FormatDetector()
        metadata_handler = MetadataHandler()
        data_validator = DataValidator()

        detector = SensitiveDetector()
        policy = ProtectionPolicy()
        tokenizer = Tokenizer()

        key_manager = KeyManager()
        token_vault = TokenVault(
            key_manager=key_manager
        )

        session_manager = SessionManager(
            token_vault=token_vault
        )

        restoration_engine = RestorationEngine(
            token_vault=token_vault
        )

        token_validator = RestorationValidator()

        handler_registry = self.create_handler_registry()
        protection_engine = tokenizer

        return DataGuardPipeline(
            format_detector=format_detector,
            handler_registry=handler_registry,
            detector=detector,
            policy=policy,
            protection_engine=protection_engine,
            session_manager=session_manager,
            metadata_handler=metadata_handler,
            restoration_engine=restoration_engine,
            token_validator=token_validator,
            data_validator=data_validator,
        )

    @staticmethod
    def create_handler_registry():

        from data_handlers.csv_handler import CSVHandler
        from data_handlers.excel_handler import ExcelHandler
        from data_handlers.json_handler import JSONHandler

        class HandlerRegistry:

            def __init__(self):

                self.handlers = {
                    "csv": CSVHandler(),
                    "excel": ExcelHandler(),
                    "json": JSONHandler(),
                }

            def get(self, data_format):

                handler = self.handlers.get(data_format)

                if handler is None:
                    raise ValueError(
                        f"Unsupported format: {data_format}"
                    )

                return handler

        return HandlerRegistry()

    @staticmethod
    def display_header():

        print("\n" + "=" * 55)
        print("                  DATAANONYMIZER")
        print("             DATA PSEUDONYMIZATION")
        print("=" * 55)

    @staticmethod
    def display_menu():

        print("\nMENU PRINCIPAL")
        print("-" * 40)
        print("1. Pseudonymiser un fichier")
        print("2. Restaurer un fichier")
        print("3. Analyser un fichier")
        print("4. Consulter les extensions supportées")
        print("0. Quitter")
        print("-" * 40)

    @staticmethod
    def get_file_path(message="Chemin du fichier : "):

        value = input(message).strip().strip('"')

        if not value:
            raise ValueError("Aucun fichier renseigné.")

        path = Path(value)

        if not path.exists() or not path.is_file():
            raise FileNotFoundError(
                f"Fichier introuvable : {path}"
            )

        return path

    @staticmethod
    def get_output_path(default_name):

        value = input(
            f"Fichier de sortie [{default_name}] : "
        ).strip().strip('"')

        return Path(value) if value else Path(default_name)

    @staticmethod
    def confirm_operation():

        return input(
            "\nConfirmer l'opération ? (o/n) : "
        ).strip().lower() == "o"

    def pseudonymize_menu(self):

        print("\n--- PSEUDONYMISATION ---")

        source = self.get_file_path()

        metadata = FileRecognizer.recognize(source)

        print(f"\nFichier : {metadata['filename']}")
        print(f"Format : {metadata['format']}")

        output = self.get_output_path(
            f"{source.stem}_pseudonymized{source.suffix}"
        )

        if not self.confirm_operation():
            print("Opération annulée.")
            return

        result = self.pipeline.pseudonymize(source)

        handler = self.pipeline.handler_registry.get(
            result.data_format
        )

        handler.write(result.data, output)

        print("\nPSEUDONYMISATION TERMINÉE")
        print(f"Fichier : {output}")
        print(f"Session : {result.session_id}")

    def restoration_menu(self):

        print("\n--- RESTAURATION ---")

        source = self.get_file_path(
            "Fichier traité par l'IA : "
        )

        FileRecognizer.recognize(source)

        output = self.get_output_path(
            f"{source.stem}_restored{source.suffix}"
        )

        if not self.confirm_operation():
            print("Opération annulée.")
            return

        result = self.pipeline.deanonymize(source)

        handler = self.pipeline.handler_registry.get(
            result.data_format
        )

        handler.write(result.data, output)

        print("\nRESTAURATION TERMINÉE")
        print(f"Fichier : {output}")
        print(f"Session : {result.session_id}")

    def analyze_menu(self):

        print("\n--- ANALYSE DE FICHIER ---")

        source = self.get_file_path()

        metadata = FileRecognizer.recognize(source)

        print("\nInformations du fichier")

        for key, value in metadata.items():
            print(f"{key} : {value}")

        data_format = self.pipeline.format_detector.detect(source)

        handler = self.pipeline.handler_registry.get(data_format)

        data = handler.load(source)

        findings = self.pipeline.detector.detect(data)

        print("\nRésultats de détection")
        print(f"Nombre de résultats : {len(findings)}")

        for finding in findings:
            print(f"- {finding}")

    @staticmethod
    def extensions_menu():

        extensions = FileRecognizer.get_supported_extensions()

        print("\nFORMATS SUPPORTÉS")

        for extension in extensions:
            print(f"- {extension}")

    @staticmethod
    def handle_error(error):

        logging.error("%s", error)

        print("\nERREUR")
        print(error)

    def run(self):

        self.display_header()

        while True:

            self.display_menu()

            choice = input("\nVotre choix : ").strip()

            try:

                if choice == "1":
                    self.pseudonymize_menu()

                elif choice == "2":
                    self.restoration_menu()

                elif choice == "3":
                    self.analyze_menu()

                elif choice == "4":
                    self.extensions_menu()

                elif choice == "0":
                    print("\nFermeture de DataAnonymizer.")
                    break

                else:
                    print("Choix invalide.")

            except KeyboardInterrupt:
                print("\nOpération interrompue.")

            except Exception as error:
                self.handle_error(error)

            input("\nAppuyez sur Entrée pour continuer...")


def main():

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
    )

    try:

        application = DataAnonymizerCLI()
        application.run()

        return 0

    except KeyboardInterrupt:

        print("\nArrêt de DataAnonymizer.")
        return 0

    except Exception:

        logging.exception(
            "Impossible de démarrer DataAnonymizer."
        )

        return 1


if __name__ == "__main__":
    sys.exit(main())
