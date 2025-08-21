import os

class Config:
    # Bot configuration
    COMMAND_PREFIX = '!'
    
    # Rate limiting configuration
    DELETION_DELAY = 0.5  # Delay between channel deletions (seconds)
    CREATION_DELAY = 0.3  # Delay between channel creations (seconds)
    
    # Confirmation timeout
    CONFIRMATION_TIMEOUT = 30  # Seconds to wait for confirmation
    
    # Maximum channels to process
    MAX_CHANNELS = 500  # Prevent abuse
    
    # Logging configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    
    # Bot token (from environment)
    BOT_TOKEN = os.getenv('DISCORD_BOT_TOKEN')
    
    @classmethod
    def validate(cls):
        """Validate configuration"""
        if not cls.BOT_TOKEN:
            raise ValueError("DISCORD_BOT_TOKEN environment variable is required")
        return True
