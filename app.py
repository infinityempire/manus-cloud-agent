import os
import logging
import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from services import llm_client, gitlab_client, github_client

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Environment variables
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")
ADMIN_USER_ID = os.getenv("ADMIN_USER_ID")

# Global state
last_artifact_path = None
last_release_url = None

def is_admin(user_id: int) -> bool:
    """Check if user is admin"""
    if not ADMIN_USER_ID:
        return True  # No admin restriction
    return str(user_id) == ADMIN_USER_ID

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    help_text = """
🤖 **Manus Cloud Agent** - Free Edition

**פקודות זמינות:**

/ask <טקסט> - שיחה עם AI (Groq/LLaMA3)
/build - הפעלת pipeline ב-GitLab
/release - פרסום APK ב-GitHub Release  
/status - מצב המערכת והארטיפקטים

**דוגמאות:**
/ask מה שלומך?
/build
/release
/status

**מופעל על ידי:** Groq AI (חינמי) + GitLab CI + GitHub
    """
    await update.message.reply_text(help_text, parse_mode='Markdown')

async def ask_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /ask command"""
    if not context.args:
        await update.message.reply_text("❌ אנא כתוב שאלה אחרי /ask")
        return
    
    question = " ".join(context.args)
    
    try:
        # Show typing indicator
        await context.bot.send_chat_action(chat_id=update.effective_chat.id, action="typing")
        
        # Get AI response
        response = llm_client.chat(question)
        await update.message.reply_text(f"🤖 {response}")
        
    except Exception as e:
        logger.error(f"Error in ask command: {e}")
        await update.message.reply_text(f"❌ שגיאה: {str(e)}")

async def build_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /build command"""
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ פקודה זו מוגבלת למנהל בלבד")
        return
    
    try:
        await update.message.reply_text("🚀 מפעיל pipeline ב-GitLab...")
        
        # Trigger pipeline
        pipeline = gitlab_client.trigger_pipeline()
        pipeline_id = pipeline["id"]
        
        await update.message.reply_text(f"✅ Pipeline #{pipeline_id} הופעל\n⏳ ממתין לסיום...")
        
        # Wait for completion
        status = gitlab_client.wait_for_pipeline(pipeline_id)
        
        if status == "success":
            await update.message.reply_text("✅ Pipeline הושלם בהצלחה!")
            
            # Try to download artifacts
            try:
                global last_artifact_path
                artifact_path = gitlab_client.get_latest_successful_artifacts()
                if artifact_path:
                    last_artifact_path = artifact_path
                    await update.message.reply_text(f"📦 ארטיפקט הורד: {os.path.basename(artifact_path)}")
                else:
                    await update.message.reply_text("⚠️ לא נמצאו ארטיפקטים")
            except Exception as e:
                await update.message.reply_text(f"⚠️ שגיאה בהורדת ארטיפקט: {str(e)}")
        else:
            await update.message.reply_text(f"❌ Pipeline נכשל: {status}")
            
    except Exception as e:
        logger.error(f"Error in build command: {e}")
        await update.message.reply_text(f"❌ שגיאה: {str(e)}")

async def release_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /release command"""
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("❌ פקודה זו מוגבלת למנהל בלבד")
        return
    
    global last_artifact_path, last_release_url
    
    if not last_artifact_path or not os.path.exists(last_artifact_path):
        await update.message.reply_text("❌ אין ארטיפקט זמין. הפעל /build תחילה")
        return
    
    try:
        await update.message.reply_text("📤 מעלה ל-GitHub Release...")
        
        # Determine asset name based on file type
        filename = os.path.basename(last_artifact_path)
        if filename.endswith('.zip'):
            asset_name = "manus-ai-android.zip"
        else:
            asset_name = "manus-ai-android.apk"
        
        # Create release with asset
        download_url = github_client.create_release_with_asset(last_artifact_path, asset_name)
        last_release_url = download_url
        
        await update.message.reply_text(
            f"✅ Release נוצר בהצלחה!\n\n"
            f"🔗 **קישור הורדה:**\n{download_url}",
            parse_mode='Markdown'
        )
        
    except Exception as e:
        logger.error(f"Error in release command: {e}")
        await update.message.reply_text(f"❌ שגיאה: {str(e)}")

async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /status command"""
    global last_artifact_path, last_release_url
    
    # Check environment variables
    env_status = []
    required_vars = [
        "TELEGRAM_TOKEN", "GROQ_API_KEY", "GITLAB_TOKEN", 
        "GITLAB_PROJECT_ID", "GITHUB_OWNER", "GITHUB_REPO", "GITHUB_TOKEN"
    ]
    
    for var in required_vars:
        value = os.getenv(var)
        if value:
            env_status.append(f"✅ {var}")
        else:
            env_status.append(f"❌ {var}")
    
    # Artifact status
    artifact_status = "❌ אין ארטיפקט"
    if last_artifact_path and os.path.exists(last_artifact_path):
        artifact_status = f"✅ {os.path.basename(last_artifact_path)}"
    
    # Release status
    release_status = "❌ אין release אחרון"
    if last_release_url:
        release_status = f"✅ {last_release_url}"
    
    # Get latest GitHub release
    try:
        latest_release = github_client.get_latest_release()
        if latest_release:
            github_status = f"✅ {latest_release.get('tag_name', 'Unknown')}"
        else:
            github_status = "❌ אין releases"
    except:
        github_status = "❌ שגיאה בגישה"
    
    status_text = f"""
📊 **מצב המערכת**

**משתני סביבה:**
{chr(10).join(env_status)}

**ארטיפקט אחרון:** {artifact_status}
**Release אחרון:** {release_status}
**GitHub Release:** {github_status}

**מודל AI:** {os.getenv('GROQ_MODEL', 'llama-3.1-8b-instant')}
**GitLab Project:** {os.getenv('GITLAB_PROJECT_ID', 'לא מוגדר')}
    """
    
    await update.message.reply_text(status_text, parse_mode='Markdown')

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle errors"""
    logger.error(f"Update {update} caused error {context.error}")

def main():
    """Main function"""
    if not TELEGRAM_TOKEN:
        logger.error("TELEGRAM_TOKEN is required")
        return
    
    # Create application
    application = Application.builder().token(TELEGRAM_TOKEN).build()
    
    # Add handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("ask", ask_command))
    application.add_handler(CommandHandler("build", build_command))
    application.add_handler(CommandHandler("release", release_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_error_handler(error_handler)
    
    # Start bot
    logger.info("Bot started")
    application.run_polling()

if __name__ == "__main__":
    main()

