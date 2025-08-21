import discord
from discord.ext import commands
import asyncio
import logging
from server_cloner import ServerCloner
from utils import format_time, create_confirmation_embed

logger = logging.getLogger(__name__)

def setup_commands(bot):
    @bot.command(name='srvclone')
    @commands.has_permissions(administrator=True)
    @commands.bot_has_permissions(administrator=True, manage_channels=True)
    async def clone_server(ctx, target_server_id: int = None):
        """
        Clone all channels and categories from a target server.
        Usage: !srvclone <target_server_id>
        """
        if target_server_id is None:
            embed = discord.Embed(
                title="❌ Missing Server ID",
                description="Please provide a target server ID to clone from.\n\n**Usage:** `!srvclone <server_id>`",
                color=discord.Color.red()
            )
            await ctx.send(embed=embed)
            return
            
        # Get target server
        target_guild = bot.get_guild(target_server_id)
        if not target_guild:
            embed = discord.Embed(
                title="❌ Server Not Found",
                description=f"I couldn't find a server with ID `{target_server_id}` or I don't have access to it.",
                color=discord.Color.red()
            )
            await ctx.send(embed=embed)
            return
            
        # Check if bot has permissions in target server
        if not target_guild.me.guild_permissions.administrator:
            embed = discord.Embed(
                title="❌ Insufficient Permissions",
                description=f"I need Administrator permissions in the target server `{target_guild.name}` to clone its structure.",
                color=discord.Color.red()
            )
            await ctx.send(embed=embed)
            return
            
        # Create confirmation embed
        confirmation_embed = create_confirmation_embed(ctx.guild, target_guild)
        
        # Send confirmation message
        confirmation_msg = await ctx.send(embed=confirmation_embed)
        
        # Add reaction buttons
        await confirmation_msg.add_reaction("✅")
        await confirmation_msg.add_reaction("❌")
        
        def check(reaction, user):
            return (
                user == ctx.author and 
                str(reaction.emoji) in ["✅", "❌"] and 
                reaction.message.id == confirmation_msg.id
            )
        
        try:
            reaction, user = await bot.wait_for('reaction_add', timeout=30.0, check=check)
            
            if str(reaction.emoji) == "❌":
                embed = discord.Embed(
                    title="❌ Operation Cancelled",
                    description="Server cloning operation has been cancelled.",
                    color=discord.Color.orange()
                )
                await confirmation_msg.edit(embed=embed)
                return
                
        except asyncio.TimeoutError:
            embed = discord.Embed(
                title="⏰ Confirmation Timeout",
                description="No response received within 30 seconds. Operation cancelled.",
                color=discord.Color.orange()
            )
            await confirmation_msg.edit(embed=embed)
            return
            
        # Start cloning process
        await start_cloning_process(ctx, confirmation_msg, target_guild)
    
    @bot.command(name='help')
    async def help_command(ctx):
        """Display help information"""
        embed = discord.Embed(
            title="🤖 Server Clone Bot Help",
            description="This bot can clone the complete channel structure from one server to another.",
            color=discord.Color.blue()
        )
        
        embed.add_field(
            name="📋 Commands",
            value="`!srvclone <server_id>` - Clone channels from target server",
            inline=False
        )
        
        embed.add_field(
            name="⚠️ Requirements",
            value="• Administrator permissions in both servers\n• Bot must be in both servers",
            inline=False
        )
        
        embed.add_field(
            name="🚨 Warning",
            value="This command will **DELETE ALL CHANNELS** in the current server before cloning!",
            inline=False
        )
        
        await ctx.send(embed=embed)
    
    @clone_server.error
    async def clone_server_error(ctx, error):
        if isinstance(error, commands.MissingPermissions):
            embed = discord.Embed(
                title="❌ Missing Permissions",
                description="You need Administrator permissions to use this command.",
                color=discord.Color.red()
            )
        elif isinstance(error, commands.BotMissingPermissions):
            embed = discord.Embed(
                title="❌ Bot Missing Permissions",
                description="I need Administrator and Manage Channels permissions to perform this operation.",
                color=discord.Color.red()
            )
        elif isinstance(error, commands.BadArgument):
            embed = discord.Embed(
                title="❌ Invalid Server ID",
                description="Please provide a valid server ID (numbers only).",
                color=discord.Color.red()
            )
        else:
            logger.error(f"Unexpected error in clone_server: {error}")
            embed = discord.Embed(
                title="❌ Unexpected Error",
                description="An unexpected error occurred. Please check the logs.",
                color=discord.Color.red()
            )
        
        try:
            await ctx.send(embed=embed)
        except discord.NotFound:
            # Channel was deleted, try to find any available channel
            for channel in ctx.guild.text_channels:
                try:
                    await channel.send(embed=embed)
                    break
                except:
                    continue

async def start_cloning_process(ctx, message, target_guild):
    """Start the server cloning process with progress updates"""
    cloner = ServerCloner(ctx.bot)
    
    # Create progress embed
    progress_embed = discord.Embed(
        title="🔄 Cloning in Progress",
        description="Starting server cloning process...",
        color=discord.Color.yellow()
    )
    progress_embed.add_field(name="Status", value="Initializing...", inline=False)
    
    await message.edit(embed=progress_embed)
    
    try:
        # Define progress callback
        async def progress_callback(status, current=0, total=0):
            progress_embed.clear_fields()
            progress_embed.add_field(name="Status", value=status, inline=False)
            
            if total > 0:
                percentage = (current / total) * 100
                progress_bar = create_progress_bar(percentage)
                progress_embed.add_field(
                    name="Progress", 
                    value=f"{progress_bar} {current}/{total} ({percentage:.1f}%)", 
                    inline=False
                )
            
            try:
                await message.edit(embed=progress_embed)
            except discord.NotFound:
                # Message may have been deleted, skip updating progress
                pass
        
        # Start cloning
        success = await cloner.clone_server(ctx.guild, target_guild, progress_callback)
        
        if success:
            success_embed = discord.Embed(
                title="✅ Cloning Complete!",
                description=f"Successfully cloned server structure from `{target_guild.name}`",
                color=discord.Color.green()
            )
        else:
            success_embed = discord.Embed(
                title="❌ Cloning Failed",
                description="The cloning process failed. Please check the logs for details.",
                color=discord.Color.red()
            )
        
        try:
            await message.edit(embed=success_embed)
        except discord.NotFound:
            # Original message may have been deleted during channel deletion
            await ctx.send(embed=success_embed)
        
    except Exception as e:
        logger.error(f"Error during cloning process: {e}")
        error_embed = discord.Embed(
            title="❌ Cloning Error",
            description=f"An error occurred during cloning: {str(e)}",
            color=discord.Color.red()
        )
        try:
            await message.edit(embed=error_embed)
        except discord.NotFound:
            # Original message may have been deleted during channel deletion
            await ctx.send(embed=error_embed)

    @commands.command(name='roleclone', aliases=['rc'])
    @commands.has_permissions(administrator=True)
    @commands.bot_has_permissions(administrator=True, manage_roles=True)
    async def clone_roles(self, ctx, server_id: int):
        """Clone roles from another server"""
        try:
            # Get target guild
            target_guild = self.bot.get_guild(server_id)
            if not target_guild:
                embed = discord.Embed(
                    title="❌ Server Not Found",
                    description="I couldn't find that server. Make sure:\n• The server ID is correct\n• I'm a member of that server\n• The server exists",
                    color=discord.Color.red()
                )
                await ctx.send(embed=embed)
                return
            
            # Check bot permissions in target guild
            if not target_guild.me.guild_permissions.view_audit_log:
                embed = discord.Embed(
                    title="❌ Missing Permissions",
                    description=f"I need Administrator permissions in `{target_guild.name}` to read roles.",
                    color=discord.Color.red()
                )
                await ctx.send(embed=embed)
                return
            
            # Create confirmation embed
            embed = discord.Embed(
                title="🎭 Role Clone Confirmation",
                description=f"**WARNING: This will delete ALL current roles and replace them with roles from:**\n`{target_guild.name}`",
                color=discord.Color.orange()
            )
            
            embed.add_field(
                name="📊 Current Server",
                value=f"**{ctx.guild.name}**\nRoles: {len([r for r in ctx.guild.roles if r.name != '@everyone' and not r.managed])}",
                inline=True
            )
            
            embed.add_field(
                name="📊 Target Server", 
                value=f"**{target_guild.name}**\nRoles: {len([r for r in target_guild.roles if r.name != '@everyone' and not r.managed])}",
                inline=True
            )
            
            embed.add_field(
                name="⚠️ What will happen:",
                value="• Delete all existing roles (except @everyone and bot roles)\n• Create roles from target server with same permissions\n• Maintain role hierarchy and order",
                inline=False
            )
            
            embed.set_footer(text="React with ✅ to confirm or ❌ to cancel | 30 second timeout")
            
            confirmation_msg = await ctx.send(embed=embed)
            await confirmation_msg.add_reaction("✅")
            await confirmation_msg.add_reaction("❌")
            
            def check(reaction, user):
                return (user == ctx.author and 
                       str(reaction.emoji) in ["✅", "❌"] and 
                       reaction.message.id == confirmation_msg.id)
            
            try:
                reaction, user = await self.bot.wait_for('reaction_add', timeout=30.0, check=check)
                
                if str(reaction.emoji) == "❌":
                    embed = discord.Embed(
                        title="❌ Role Clone Cancelled",
                        description="Role cloning operation has been cancelled.",
                        color=discord.Color.red()
                    )
                    await confirmation_msg.edit(embed=embed)
                    return
                
                elif str(reaction.emoji) == "✅":
                    await start_role_cloning_process(ctx, confirmation_msg, target_guild)
                    
            except asyncio.TimeoutError:
                embed = discord.Embed(
                    title="⏰ Role Clone Timeout",
                    description="Role cloning confirmation timed out.",
                    color=discord.Color.red()
                )
                await confirmation_msg.edit(embed=embed)
                
        except Exception as e:
            logger.error(f"Error in role clone command: {e}")
            embed = discord.Embed(
                title="❌ Error",
                description="An error occurred while setting up role cloning.",
                color=discord.Color.red()
            )
            
            await ctx.send(embed=embed)
    
    @clone_roles.error
    async def clone_roles_error(ctx, error):
        if isinstance(error, commands.MissingPermissions):
            embed = discord.Embed(
                title="❌ Missing Permissions",
                description="You need Administrator permissions to use this command.",
                color=discord.Color.red()
            )
        elif isinstance(error, commands.BotMissingPermissions):
            embed = discord.Embed(
                title="❌ Bot Missing Permissions",
                description="I need Administrator and Manage Roles permissions to perform this operation.",
                color=discord.Color.red()
            )
        elif isinstance(error, commands.BadArgument):
            embed = discord.Embed(
                title="❌ Invalid Server ID",
                description="Please provide a valid server ID (numbers only).",
                color=discord.Color.red()
            )
        else:
            logger.error(f"Unexpected error in clone_roles: {error}")
            embed = discord.Embed(
                title="❌ Unexpected Error",
                description="An unexpected error occurred. Please check the logs.",
                color=discord.Color.red()
            )
        
        try:
            await ctx.send(embed=embed)
        except discord.NotFound:
            # Channel was deleted, try to find any available channel
            for channel in ctx.guild.text_channels:
                try:
                    await channel.send(embed=embed)
                    break
                except:
                    continue

async def start_role_cloning_process(ctx, message, target_guild):
    """Start the role cloning process with progress updates"""
    cloner = ServerCloner(ctx.bot)
    
    # Create progress embed
    progress_embed = discord.Embed(
        title="🎭 Role Cloning in Progress",
        description="Starting role cloning process...",
        color=discord.Color.yellow()
    )
    progress_embed.add_field(name="Status", value="Initializing...", inline=False)
    
    await message.edit(embed=progress_embed)
    
    try:
        # Define progress callback
        async def progress_callback(status, current=0, total=0):
            progress_embed.clear_fields()
            progress_embed.add_field(name="Status", value=status, inline=False)
            
            if total > 0:
                percentage = (current / total) * 100
                progress_bar = create_progress_bar(percentage)
                progress_embed.add_field(
                    name="Progress", 
                    value=f"{progress_bar} {current}/{total} ({percentage:.1f}%)", 
                    inline=False
                )
            
            try:
                await message.edit(embed=progress_embed)
            except discord.NotFound:
                # Message may have been deleted, skip updating progress
                pass
        
        # Start role cloning
        success = await cloner.clone_roles(ctx.guild, target_guild, progress_callback)
        
        if success:
            success_embed = discord.Embed(
                title="✅ Role Cloning Complete!",
                description=f"Successfully cloned roles from `{target_guild.name}`",
                color=discord.Color.green()
            )
        else:
            success_embed = discord.Embed(
                title="❌ Role Cloning Failed",
                description="The role cloning process failed. Please check the logs for details.",
                color=discord.Color.red()
            )
        
        try:
            await message.edit(embed=success_embed)
        except discord.NotFound:
            # Original message may have been deleted during role deletion
            await ctx.send(embed=success_embed)
        
    except Exception as e:
        logger.error(f"Error during role cloning process: {e}")
        error_embed = discord.Embed(
            title="❌ Role Cloning Error",
            description=f"An error occurred during role cloning: {str(e)}",
            color=discord.Color.red()
        )
        try:
            await message.edit(embed=error_embed)
        except discord.NotFound:
            # Original message may have been deleted during role deletion
            await ctx.send(embed=error_embed)

def create_progress_bar(percentage, length=20):
    """Create a visual progress bar"""
    filled = int(length * percentage / 100)
    bar = "█" * filled + "░" * (length - filled)
    return f"[{bar}]"
