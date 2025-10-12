# Architecture Overview

## System Design

The Screen Time Tracker follows a layered architecture with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────┐
│                        CLI Layer                            │
├─────────────────────────────────────────────────────────────┤
│                      Web Layer                              │
├─────────────────────────────────────────────────────────────┤
│                    Services Layer                           │
├─────────────────────────────────────────────────────────────┤
│                      Core Layer                             │
├─────────────────────────────────────────────────────────────┤
│                    Database Layer                           │
└─────────────────────────────────────────────────────────────┘
```

## Design Patterns

### 1. Singleton Pattern
**Used in**: Configuration management
**Purpose**: Ensure single configuration instance across the application
**Implementation**: `Config` class with `__new__` method

### 2. Repository Pattern
**Used in**: Database operations
**Purpose**: Abstract database access and provide clean data interface
**Implementation**: `DatabaseManager` class with CRUD operations

### 3. Strategy Pattern
**Used in**: Activity logging, sync operations
**Purpose**: Allow different behaviors for different activity types
**Implementation**: `ActivityStrategy` and `SyncStrategy` abstract classes

### 4. Observer Pattern
**Used in**: Daemon event handling
**Purpose**: Decouple daemon from event handlers
**Implementation**: `DaemonObserver` interface with notification system

### 5. Command Pattern
**Used in**: CLI command execution
**Purpose**: Encapsulate operations as objects
**Implementation**: `Command` abstract class with concrete implementations

### 6. Facade Pattern
**Used in**: Service layer
**Purpose**: Provide simplified interface to complex subsystems
**Implementation**: `DataService`, `GitService`, `SyncService`

### 7. MVC Pattern
**Used in**: Web interface
**Purpose**: Separate concerns in web application
**Implementation**: FastAPI with separate models, views, and controllers

## Component Responsibilities

### Core Layer
- **Config**: Centralized configuration management
- **DatabaseManager**: Database operations and data access
- **ScreenTimeTracker**: Main tracking logic with strategy pattern
- **Models**: Data models and DTOs

### Services Layer
- **DataService**: Facade for all data operations
- **GitService**: Git operations and repository management
- **SyncService**: Data synchronization with Git

### Daemon Layer
- **ScreenTimeDaemon**: Background process with observer pattern
- **DaemonManager**: Daemon lifecycle management with command pattern

### Web Layer
- **WebServer**: FastAPI application with MVC structure
- **APIRouter**: RESTful API endpoints
- **TemplateManager**: HTML template rendering

### CLI Layer
- **Main**: Command-line interface entry point
- **DaemonCLI**: Daemon management commands
- **WebCLI**: Web server management commands

## Data Flow

1. **Activity Logging**:
   ```
   Daemon → ScreenTimeTracker → ActivityStrategy → DatabaseManager → SQLite
   ```

2. **Web Dashboard**:
   ```
   Browser → WebServer → DataService → DatabaseManager → SQLite
   ```

3. **Auto-Sync**:
   ```
   SyncService → GitService → Git Repository
   ```

4. **Configuration**:
   ```
   Environment/Config File → Config Singleton → All Components
   ```

## Key Design Decisions

### 1. Layered Architecture
- **Rationale**: Clear separation of concerns, testability, maintainability
- **Benefits**: Easy to modify individual layers without affecting others

### 2. Strategy Pattern for Activities
- **Rationale**: Different activity types may have different logging requirements
- **Benefits**: Extensible, easy to add new activity types

### 3. Repository Pattern for Data Access
- **Rationale**: Abstract database operations, enable testing with mocks
- **Benefits**: Database-agnostic code, easier testing

### 4. Observer Pattern for Daemon
- **Rationale**: Decouple daemon from specific event handlers
- **Benefits**: Extensible event system, loose coupling

### 5. Configuration Singleton
- **Rationale**: Single source of truth for configuration
- **Benefits**: Consistent configuration across all components

## Scalability Considerations

### Horizontal Scaling
- Database can be moved to external service (PostgreSQL, MySQL)
- Web server can be load balanced
- Daemon can run on multiple machines

### Vertical Scaling
- Database operations are optimized with indexes
- Memory usage is controlled with pagination
- Logging is configurable to reduce I/O

### Performance Optimizations
- Database indexes on frequently queried columns
- Pagination for large datasets
- Configurable logging intervals
- Efficient data models with minimal memory footprint

## Security Considerations

### Data Protection
- Database file permissions
- No sensitive data in logs
- Environment variable configuration

### Access Control
- Web interface can be restricted by host/port
- Git operations use system credentials
- No authentication implemented (local use only)

## Monitoring and Observability

### Logging
- Structured logging with different levels
- Separate log files for different components
- Configurable log retention

### Metrics
- Database entry counts
- Sync status and timing
- Daemon uptime and activity

### Health Checks
- Daemon process monitoring
- Database connectivity checks
- Git repository status
