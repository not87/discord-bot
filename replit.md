# Overview

A Discord bot that clones the complete channel structure from one Discord server to another. The bot performs destructive operations by deleting all existing channels in the target server and recreating the entire hierarchy from a source server, including categories, text channels, voice channels, and their permissions. Built with discord.py, the bot includes safety features like confirmation prompts, rate limiting, and comprehensive logging.

## Recent Changes

- **August 21, 2025**: Enhanced role cloning, channel deletion, message purging, and welcome system
  - Fixed role cloning order to maintain exact hierarchy from source server
  - Roles now created with proper positioning and exact permissions
  - Added `!channeldel` command with three modes: current channel, by ID, and by name
  - Added `!purge [amount]` command for fast bulk message deletion (up to 10,000 messages)
  - Added `!purgeuser [user] [amount]` command to delete messages from specific users
  - Added welcome message system with `!setwelcome`, `!removewelcome`, and `!testwelcome` commands
  - Welcome messages automatically sent when new members join server
  - All deletion commands include safety confirmations and timeout protections

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Bot Framework
- **Discord.py Commands Framework**: Uses the discord.py library's commands extension for structured command handling and permission management
- **Command-based Architecture**: Single primary command (`!srvclone`) with built-in permission checks and error handling
- **Event-driven Design**: Leverages Discord's event system for bot lifecycle management

## Core Components
- **ServerCloner Class**: Main business logic for analyzing source server structure and recreating it in the target server
- **Bot Commands Module**: Command definitions with permission validation and user interaction handling
- **Configuration Management**: Centralized config class for rate limiting, timeouts, and environment variables
- **Utility Functions**: Helper functions for formatting, embed creation, and time estimation

## Safety and Rate Limiting
- **Confirmation System**: Multi-step confirmation process with timeout to prevent accidental destructive operations
- **Rate Limiting**: Built-in delays between API calls to respect Discord's rate limits
- **Permission Validation**: Administrator permission requirements for both source and target servers
- **Progress Tracking**: Real-time progress updates during long-running operations

## Error Handling and Logging
- **Comprehensive Logging**: File and console logging with configurable log levels
- **Graceful Error Recovery**: Structured exception handling with user-friendly error messages
- **Operation Validation**: Pre-flight checks for permissions, server access, and channel limits

## Data Flow Architecture
- **Structure Analysis**: Extracts complete server hierarchy including categories, channels, and permissions
- **Batch Processing**: Processes channel deletion and creation in controlled batches
- **State Management**: Maintains operation state for progress tracking and error recovery

# External Dependencies

## Core Dependencies
- **discord.py**: Official Discord API wrapper for Python bot development
- **asyncio**: Python's built-in asynchronous programming library for handling concurrent Discord API operations

## Discord API Integration
- **Discord Bot API**: Complete integration with Discord's REST API for server and channel management
- **Gateway Connection**: Real-time event handling through Discord's WebSocket gateway
- **Permission System**: Integration with Discord's role-based permission model

## Environment Configuration
- **Environment Variables**: Bot token management through system environment variables
- **File System**: Local file logging and configuration management

## Rate Limiting Compliance
- **Discord Rate Limits**: Built-in compliance with Discord's API rate limiting requirements
- **Backoff Strategies**: Configurable delays to prevent API abuse and ensure reliable operation