# Discord Server Clone Bot

A powerful Discord bot that can completely clone the channel structure from one server to another, including categories, text channels, voice channels, and their permissions.

## ⚠️ Important Warning

This bot performs **DESTRUCTIVE OPERATIONS** that cannot be undone. It will:
- **DELETE ALL CHANNELS** in the server where the command is run
- Clone the complete structure from the target server
- Overwrite all existing channel configurations

**Use with extreme caution and always have backups!**

## 🚀 Features

- **Complete Server Cloning**: Copies all categories, text channels, and voice channels
- **Permission Preservation**: Maintains channel permissions where possible
- **Hierarchical Structure**: Recreates channels in the correct order and category structure
- **Rate Limiting**: Built-in delays to avoid Discord API restrictions
- **Progress Tracking**: Real-time progress updates during the cloning process
- **Confirmation System**: Requires explicit confirmation before destructive operations
- **Comprehensive Logging**: Detailed logs for debugging and monitoring

## 📋 Requirements

### Permissions Required
The bot needs **Administrator** permissions in both:
- The source server (where the command is run)
- The target server (to clone from)

### Environment Variables
- `DISCORD_BOT_TOKEN`: Your Discord bot token

## 🛠️ Setup Instructions

### 1. Create Discord Application
1. Go to [Discord Developer Portal](https://discord.com/developers/applications)
2. Create a new application
3. Go to "Bot" section and create a bot
4. Copy the bot token
5. Enable "Message Content Intent" under "Privileged Gateway Intents"

### 2. Invite Bot to Your Servers
1. Go to the "OAuth2" > "URL Generator" section in your Discord application
2. Select these scopes:
   - `bot`
   - `applications.commands`
3. Select these bot permissions:
   - `Administrator` (recommended for full functionality)
   - Or at minimum: `Manage Channels`, `Manage Roles`, `View Channels`
4. Copy the generated URL and visit it to invite the bot to your servers
5. The bot needs to be in BOTH servers (the one you want to wipe and the one you want to clone from)

### 3. Install and Run
1. Set the environment variable:
   ```bash
   export DISCORD_BOT_TOKEN="your_bot_token_here"
   ```
2. Install dependencies:
   ```bash
   pip install discord.py
   ```
3. Run the bot:
   ```bash
   python main.py
   ```

## 📝 Usage

### Basic Command
```
!srvclone <target_server_id>
```

### Example
```
!srvclone 123456789012345678
```

This will:
1. Show a confirmation message with details about both servers
2. Wait for you to react with ✅ to confirm or ❌ to cancel
3. Delete ALL channels in the current server
4. Clone all categories, text channels, and voice channels from the target server
5. Recreate the exact structure with permissions

### Help Command
```
!help
```
Shows available commands and usage information.

## ⚠️ Safety Features

- **Confirmation Required**: The bot will ask for explicit confirmation before proceeding
- **Permission Checks**: Validates that you have Administrator permissions
- **Rate Limiting**: Built-in delays to respect Discord's API limits
- **Progress Updates**: Real-time progress during the cloning process
- **Comprehensive Logging**: All operations are logged for debugging

## 🔧 Configuration

You can modify settings in `config.py`:
- `DELETION_DELAY`: Delay between channel deletions (default: 0.5s)
- `CREATION_DELAY`: Delay between channel creations (default: 0.3s)
- `CONFIRMATION_TIMEOUT`: Time to wait for confirmation (default: 30s)
- `MAX_CHANNELS`: Maximum channels to process (default: 500)

## 🚨 Important Notes

1. **This operation is IRREVERSIBLE** - make sure you have backups
2. **Bot needs to be in both servers** before running the command
3. **Administrator permissions required** in both servers
4. **Voice channels will also be deleted and recreated**
5. **All existing messages will be lost** when channels are deleted

## 🔍 Troubleshooting

- **"Server Not Found"**: Make sure the bot is invited to both servers
- **"Missing Permissions"**: Grant Administrator permissions to the bot
- **"Invalid Server ID"**: Right-click a server name and "Copy Server ID" (Developer Mode required)

## 📄 License

This project is open source. Use at your own risk.