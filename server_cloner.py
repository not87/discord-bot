import discord
import asyncio
import logging
from typing import List, Dict, Optional, Callable
from config import Config

logger = logging.getLogger(__name__)

class ServerCloner:
    def __init__(self, bot):
        self.bot = bot
        
    async def clone_roles(self, source_guild: discord.Guild, target_guild: discord.Guild, 
                         progress_callback: Optional[Callable] = None) -> bool:
        """
        Clone roles from target_guild to source_guild
        
        Args:
            source_guild: The guild to clone roles TO (existing roles will be deleted)
            target_guild: The guild to clone roles FROM
            progress_callback: Optional callback for progress updates
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            logger.info(f"Starting role clone from {target_guild.name} to {source_guild.name}")
            
            # Step 1: Delete existing roles (except @everyone and bot roles)
            if progress_callback:
                await progress_callback("🗑️ Deleting existing roles...")
            
            await self._delete_roles(source_guild, progress_callback)
            
            # Step 2: Get target server roles
            if progress_callback:
                await progress_callback("📋 Analyzing target server roles...")
            
            target_roles = await self._get_roles_structure(target_guild)
            
            # Step 3: Create the roles
            if progress_callback:
                await progress_callback("🎭 Creating roles...")
            
            await self._create_roles(source_guild, target_roles, progress_callback)
            
            logger.info("Role cloning completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error during role cloning: {e}")
            return False

    async def clone_server(self, source_guild: discord.Guild, target_guild: discord.Guild, 
                          progress_callback: Optional[Callable] = None) -> bool:
        """
        Clone complete server structure from target_guild to source_guild
        
        Args:
            source_guild: The guild to clone TO (will be wiped first)
            target_guild: The guild to clone FROM
            progress_callback: Optional callback for progress updates
            
        Returns:
            bool: True if successful, False otherwise
        """
        try:
            logger.info(f"Starting clone from {target_guild.name} to {source_guild.name}")
            
            # Step 1: Delete all channels in source guild
            if progress_callback:
                await progress_callback("🗑️ Deleting existing channels...")
            
            await self._delete_all_channels(source_guild, progress_callback)
            
            # Step 2: Get target server structure
            if progress_callback:
                await progress_callback("📋 Analyzing target server structure...")
            
            target_structure = await self._get_server_structure(target_guild)
            
            # Step 3: Clone the structure
            if progress_callback:
                await progress_callback("🏗️ Creating new channels...")
            
            await self._create_server_structure(source_guild, target_structure, progress_callback)
            
            logger.info("Server cloning completed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error during server cloning: {e}")
            return False
    
    async def _delete_all_channels(self, guild: discord.Guild, progress_callback: Optional[Callable] = None):
        """Delete all channels in the guild"""
        # Get all channels except the system channel and rules channel
        all_channels = []
        
        # First collect all non-category channels
        for channel in guild.channels:
            if not isinstance(channel, discord.CategoryChannel):
                all_channels.append(channel)
        
        # Then collect all category channels (delete them last so non-category channels go first)
        for channel in guild.channels:
            if isinstance(channel, discord.CategoryChannel):
                all_channels.append(channel)
        
        total_channels = len(all_channels)
        logger.info(f"Deleting {total_channels} channels from {guild.name}")
        
        for i, channel in enumerate(all_channels):
            try:
                # Skip system channels that can't be deleted
                if (hasattr(guild, 'system_channel') and channel == guild.system_channel) or \
                   (hasattr(guild, 'rules_channel') and channel == guild.rules_channel):
                    continue
                    
                if progress_callback:
                    await progress_callback(
                        f"🗑️ Deleting {channel.type.name}: {channel.name}",
                        i + 1,
                        total_channels
                    )
                
                await channel.delete(reason="Server clone operation")
                logger.info(f"Deleted {channel.type.name} channel: {channel.name}")
                
                # Rate limiting
                await asyncio.sleep(Config.DELETION_DELAY)
                
            except discord.NotFound:
                # Channel already deleted
                logger.info(f"Channel {channel.name} already deleted")
                continue
            except discord.Forbidden:
                logger.warning(f"No permission to delete channel: {channel.name}")
            except Exception as e:
                logger.error(f"Error deleting channel {channel.name}: {e}")
    
    async def _get_server_structure(self, guild: discord.Guild) -> Dict:
        """Get the complete structure of the target server"""
        structure = {
            'categories': [],
            'text_channels': [],
            'voice_channels': []
        }
        
        # Get categories and their channels
        for category in guild.categories:
            category_data = {
                'name': category.name,
                'position': category.position,
                'permissions': self._get_permission_overwrites(category),
                'channels': []
            }
            
            # Get channels in this category
            for channel in category.channels:
                channel_data = {
                    'name': channel.name,
                    'type': channel.type,
                    'position': channel.position,
                    'permissions': self._get_permission_overwrites(channel)
                }
                
                # Add channel-specific data
                if isinstance(channel, discord.TextChannel):
                    channel_data.update({
                        'topic': channel.topic,
                        'slowmode_delay': channel.slowmode_delay,
                        'nsfw': channel.nsfw
                    })
                elif isinstance(channel, discord.VoiceChannel):
                    channel_data.update({
                        'bitrate': channel.bitrate,
                        'user_limit': channel.user_limit
                    })
                
                category_data['channels'].append(channel_data)
            
            structure['categories'].append(category_data)
        
        # Get channels not in any category
        for channel in guild.channels:
            if channel.category is None and not isinstance(channel, discord.CategoryChannel):
                channel_data = {
                    'name': channel.name,
                    'type': channel.type,
                    'position': channel.position,
                    'permissions': self._get_permission_overwrites(channel)
                }
                
                if isinstance(channel, discord.TextChannel):
                    channel_data.update({
                        'topic': channel.topic,
                        'slowmode_delay': channel.slowmode_delay,
                        'nsfw': channel.nsfw
                    })
                    structure['text_channels'].append(channel_data)
                elif isinstance(channel, discord.VoiceChannel):
                    channel_data.update({
                        'bitrate': channel.bitrate,
                        'user_limit': channel.user_limit
                    })
                    structure['voice_channels'].append(channel_data)
        
        # Sort by position to maintain order
        structure['categories'].sort(key=lambda x: x['position'])
        structure['text_channels'].sort(key=lambda x: x['position'])
        structure['voice_channels'].sort(key=lambda x: x['position'])
        
        # Sort channels within each category by position as well
        for category in structure['categories']:
            category['channels'].sort(key=lambda x: x['position'])
        
        return structure
    
    async def _create_server_structure(self, guild: discord.Guild, structure: Dict, 
                                     progress_callback: Optional[Callable] = None):
        """Create the server structure based on the provided data"""
        total_items = (len(structure['categories']) + 
                      len(structure['text_channels']) + 
                      len(structure['voice_channels']))
        
        # Calculate total channels in categories
        for category in structure['categories']:
            total_items += len(category['channels'])
        
        current_item = 0
        
        # Create categories first
        category_map = {}
        for category_data in structure['categories']:
            try:
                if progress_callback:
                    await progress_callback(
                        f"🏗️ Creating category: {category_data['name']}",
                        current_item,
                        total_items
                    )
                
                overwrites = self._convert_permission_overwrites(guild, category_data['permissions'])
                category = await guild.create_category(
                    name=category_data['name'],
                    overwrites=overwrites,
                    reason="Server clone operation"
                )
                
                category_map[category_data['name']] = category
                current_item += 1
                
                # Create channels in this category
                for channel_data in category_data['channels']:
                    try:
                        if progress_callback:
                            await progress_callback(
                                f"🏗️ Creating channel: {channel_data['name']}",
                                current_item,
                                total_items
                            )
                        
                        await self._create_channel(guild, channel_data, category, category_data['name'])
                        current_item += 1
                        
                        await asyncio.sleep(Config.CREATION_DELAY)
                        
                    except Exception as e:
                        logger.error(f"Error creating channel {channel_data['name']}: {e}")
                        current_item += 1
                
                logger.info(f"Created category: {category_data['name']}")
                await asyncio.sleep(Config.CREATION_DELAY)
                
            except Exception as e:
                logger.error(f"Error creating category {category_data['name']}: {e}")
                current_item += len(category_data['channels']) + 1
        
        # Create standalone text channels
        for channel_data in structure['text_channels']:
            try:
                if progress_callback:
                    await progress_callback(
                        f"🏗️ Creating text channel: {channel_data['name']}",
                        current_item,
                        total_items
                    )
                
                await self._create_channel(guild, channel_data)
                current_item += 1
                await asyncio.sleep(Config.CREATION_DELAY)
                
            except Exception as e:
                logger.error(f"Error creating text channel {channel_data['name']}: {e}")
                current_item += 1
        
        # Create standalone voice channels
        for channel_data in structure['voice_channels']:
            try:
                if progress_callback:
                    await progress_callback(
                        f"🏗️ Creating voice channel: {channel_data['name']}",
                        current_item,
                        total_items
                    )
                
                await self._create_channel(guild, channel_data)
                current_item += 1
                await asyncio.sleep(Config.CREATION_DELAY)
                
            except Exception as e:
                logger.error(f"Error creating voice channel {channel_data['name']}: {e}")
                current_item += 1
    
    async def _create_channel(self, guild: discord.Guild, channel_data: Dict, 
                            category: Optional[discord.CategoryChannel] = None, category_name: str = ""):
        """Create a single channel based on the provided data"""
        overwrites = self._convert_permission_overwrites(guild, channel_data['permissions'])
        
        if channel_data['type'] == discord.ChannelType.text:
            channel = await guild.create_text_channel(
                name=channel_data['name'],
                category=category,
                overwrites=overwrites,
                topic=channel_data.get('topic'),
                slowmode_delay=channel_data.get('slowmode_delay', 0),
                nsfw=channel_data.get('nsfw', False),
                reason="Server clone operation"
            )
        elif channel_data['type'] == discord.ChannelType.voice:
            channel = await guild.create_voice_channel(
                name=channel_data['name'],
                category=category,
                overwrites=overwrites,
                bitrate=min(int(channel_data.get('bitrate', 64000)), int(guild.bitrate_limit)),
                user_limit=channel_data.get('user_limit', 0),
                reason="Server clone operation"
            )
        else:
            logger.warning(f"Unsupported channel type: {channel_data['type']}")
            return
        
        category_info = f" in {category_name}" if category_name else ""
        logger.info(f"Created {channel_data['type'].name} channel: {channel_data['name']}{category_info}")
    
    async def _delete_roles(self, guild: discord.Guild, progress_callback: Optional[Callable] = None):
        """Delete all roles except @everyone and bot roles"""
        roles_to_delete = []
        
        # Get roles to delete (skip @everyone, bot roles, and managed roles)
        for role in guild.roles:
            if (role.name != "@everyone" and 
                not role.managed and 
                not role.is_bot_managed() and 
                role != guild.default_role):
                roles_to_delete.append(role)
        
        total_roles = len(roles_to_delete)
        logger.info(f"Deleting {total_roles} roles from {guild.name}")
        
        for i, role in enumerate(roles_to_delete):
            try:
                if progress_callback:
                    await progress_callback(
                        f"🗑️ Deleting role: {role.name}",
                        i,
                        total_roles
                    )
                
                await role.delete(reason="Role clone operation")
                logger.info(f"Deleted role: {role.name}")
                await asyncio.sleep(Config.DELETION_DELAY)
                
            except Exception as e:
                logger.error(f"Error deleting role {role.name}: {e}")
    
    async def _get_roles_structure(self, guild: discord.Guild) -> List[Dict]:
        """Get the roles structure from a guild"""
        roles_data = []
        
        # Get all roles except @everyone and bot roles
        for role in guild.roles:
            if (role.name != "@everyone" and 
                not role.managed and 
                not role.is_bot_managed() and 
                role != guild.default_role):
                
                role_data = {
                    'name': role.name,
                    'color': role.color,
                    'hoist': role.hoist,
                    'mentionable': role.mentionable,
                    'permissions': role.permissions,
                    'position': role.position
                }
                roles_data.append(role_data)
        
        # Sort by position to maintain hierarchy
        roles_data.sort(key=lambda x: x['position'])
        
        logger.info(f"Found {len(roles_data)} roles to clone from {guild.name}")
        return roles_data
    
    async def _create_roles(self, guild: discord.Guild, roles_data: List[Dict], 
                           progress_callback: Optional[Callable] = None):
        """Create roles in the guild in correct order"""
        total_roles = len(roles_data)
        created_roles = []
        
        # Create roles from lowest position to highest (reverse order for proper hierarchy)
        for i, role_data in enumerate(reversed(roles_data)):
            try:
                if progress_callback:
                    await progress_callback(
                        f"🎭 Creating role: {role_data['name']}",
                        i,
                        total_roles
                    )
                
                # Create the role
                role = await guild.create_role(
                    name=role_data['name'],
                    color=role_data['color'],
                    hoist=role_data['hoist'],
                    mentionable=role_data['mentionable'],
                    permissions=role_data['permissions'],
                    reason="Role clone operation"
                )
                
                created_roles.append((role, role_data['position']))
                logger.info(f"Created role: {role_data['name']}")
                await asyncio.sleep(Config.CREATION_DELAY)
                
            except Exception as e:
                logger.error(f"Error creating role {role_data['name']}: {e}")
        
        # Now reorder roles to match original positions
        if progress_callback:
            await progress_callback("🔄 Reordering roles to match hierarchy...")
        
        # Sort by original position (highest first for Discord API)
        created_roles.sort(key=lambda x: x[1], reverse=True)
        
        # Move roles to correct positions
        for role, original_position in created_roles:
            try:
                await role.edit(position=original_position, reason="Role positioning")
                await asyncio.sleep(0.5)  # Small delay between position changes
            except Exception as e:
                logger.error(f"Error positioning role {role.name}: {e}")
    
    def _get_permission_overwrites(self, channel) -> List[Dict]:
        """Get permission overwrites for a channel"""
        overwrites = []
        for target, overwrite in channel.overwrites.items():
            overwrites.append({
                'id': target.id,
                'type': 'role' if isinstance(target, discord.Role) else 'member',
                'allow': overwrite.pair()[0].value,
                'deny': overwrite.pair()[1].value
            })
        return overwrites
    
    def _convert_permission_overwrites(self, guild: discord.Guild, overwrites_data: List[Dict]) -> Dict:
        """Convert permission overwrite data back to Discord objects"""
        overwrites = {}
        
        for overwrite_data in overwrites_data:
            try:
                if overwrite_data['type'] == 'role':
                    target = guild.get_role(overwrite_data['id'])
                else:
                    target = guild.get_member(overwrite_data['id'])
                
                if target:
                    allow = discord.Permissions(overwrite_data['allow'])
                    deny = discord.Permissions(overwrite_data['deny'])
                    overwrites[target] = discord.PermissionOverwrite.from_pair(allow, deny)
                    
            except Exception as e:
                logger.warning(f"Could not convert permission overwrite: {e}")
        
        return overwrites
