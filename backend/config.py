from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application configuration settings"""

    # AWS Configuration
    aws_region: str = "us-east-1"
    aws_access_key_id: Optional[str] = None
    aws_secret_access_key: Optional[str] = None

    # Amazon Nova Model IDs
    nova_pro_model_id: str = "us.amazon.nova-pro-v1:0"
    nova_lite_model_id: str = "us.amazon.nova-lite-v1:0"
    nova_micro_model_id: str = "us.amazon.nova-micro-v1:0"

    # Application Settings
    upload_dir: str = "./uploads"
    max_file_size: int = 10485760  # 10MB
    allowed_extensions: str = "pdf,docx,txt"

    # Development
    debug: bool = True
    mock_mode: bool = False

    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
