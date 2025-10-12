"""
Web Server using MVC pattern
"""

import logging
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import uvicorn

from ..core.config import Config
from ..services.data import DataService
from ..services.sync import SyncService
from .api import APIRouter
from .templates import TemplateManager


class WebServer:
    """
    Web Server using MVC pattern
    Provides web interface for screen time tracking
    """
    
    def __init__(self, config: Optional[Config] = None, 
                 data_service: Optional[DataService] = None,
                 sync_service: Optional[SyncService] = None):
        self.config = config or Config()
        self.data_service = data_service or DataService(self.config)
        self.sync_service = sync_service or SyncService(self.config)
        self.logger = logging.getLogger(__name__)
        
        # Setup logging
        self._setup_logging()
        
        # Create FastAPI app
        self.app = FastAPI(
            title="Screen Time Tracker Dashboard",
            description="A web interface to visualize and manage screen time data.",
            version="1.0.0",
        )
        
        # Setup routes
        self._setup_routes()
        
        # Setup static files and templates
        self._setup_static_files()
        self._setup_templates()
    
    def _setup_logging(self):
        """Setup logging for the web server"""
        log_dir = Path(self.config.get_log_directory())
        log_dir.mkdir(exist_ok=True)
        
        log_file = log_dir / "web_server.log"
        
        logging.basicConfig(
            level=getattr(logging, self.config.web.log_level),
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
    
    def _setup_routes(self):
        """Setup all routes"""
        # API routes
        api_router = APIRouter(self.data_service, self.sync_service)
        self.app.include_router(api_router.router, prefix="/api")
        
        # Web routes
        self._setup_web_routes()
    
    def _setup_web_routes(self):
        """Setup web page routes"""
        template_manager = TemplateManager()
        
        @self.app.get("/", response_class=HTMLResponse)
        async def dashboard(request: Request, days: int = 7):
            """Dashboard page"""
            self.logger.info(f"Dashboard request received - days: {days}")
            
            # Get data for dashboard
            summary_stats = self.data_service.get_summary_stats(days)
            daily_stats = self.data_service.get_daily_stats(days)
            hourly_stats = self.data_service.get_hourly_stats(days)
            weekly_summary = self.data_service.get_weekly_summary(days)
            
            return template_manager.render_dashboard(
                request=request,
                summary_stats=summary_stats,
                daily_stats=daily_stats,
                hourly_stats=hourly_stats,
                weekly_summary=weekly_summary,
                days=days
            )
        
        @self.app.get("/entries", response_class=HTMLResponse)
        async def entries_page(request: Request, days: int = 30, limit: int = 100):
            """Entries page"""
            self.logger.info(f"Entries page request - days: {days}, limit: {limit}")
            
            entries = self.data_service.get_entries(days, limit)
            
            return template_manager.render_entries(
                request=request,
                entries=entries,
                days=days,
                limit=limit
            )
    
    def _setup_static_files(self):
        """Setup static file serving"""
        static_dir = Path(__file__).parent / "static"
        if static_dir.exists():
            self.app.mount("/static", StaticFiles(directory=static_dir), name="static")
    
    def _setup_templates(self):
        """Setup template engine"""
        template_dir = Path(__file__).parent / "templates"
        if template_dir.exists():
            self.templates = Jinja2Templates(directory=template_dir)
    
    def run(self, host: Optional[str] = None, port: Optional[int] = None, 
            debug: Optional[bool] = None):
        """Run the web server"""
        host = host or self.config.web.host
        port = port or self.config.web.port
        debug = debug if debug is not None else self.config.web.debug
        
        self.logger.info(f"Starting web server on {host}:{port}")
        
        uvicorn.run(
            self.app,
            host=host,
            port=port,
            log_level=self.config.daemon.log_level.lower()
        )
    
    def get_app(self) -> FastAPI:
        """Get the FastAPI app instance"""
        return self.app
