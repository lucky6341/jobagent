# AI Data Tools Application

## Overview

This is a full-stack web application that provides AI-powered data science tools to help data scientists and analysts with common tasks like data cleaning, feature engineering, ML debugging, SQL translation, and business metrics design. The application uses Django backend with HTML/CSS/JS frontend and modern UI/UX from 21st.dev.

## User Preferences

Preferred communication style: Simple, everyday language.
No authentication required - direct access to tools.
Architecture: Django backend with HTML/CSS/JS frontend.
UI/UX: Modern design elements from 21st.dev.

## System Architecture

### Frontend Architecture
- **Technology**: Pure HTML5, CSS3, Vanilla JavaScript
- **UI Framework**: Modern CSS with glass morphism and cyberpunk styling from attached assets
- **Build Tool**: Django static files system
- **Styling**: Custom cyberpunk/neon theme with particle animations and glass effects
- **Interactivity**: Vanilla JS with modern ES6+ features

### Backend Architecture
- **Framework**: Django 4.2+ with Django REST Framework
- **Database**: SQLite for Replit compatibility
- **Language**: Python 3.11+
- **File Handling**: Django file upload handling for CSV/Excel files
- **AI Integration**: DeepSeek API for intelligent data analysis and suggestions
- **Task Processing**: Background processing for AI analysis

### Database Design
- **Primary Database**: SQLite for simplicity and Replit compatibility
- **Tool Usage Tracking**: Track usage patterns and file uploads
- **File Storage**: Local file system with Django media handling

## Key Components

### AI-Powered Tools
1. **Data Janitor**: Analyzes uploaded CSV/Excel files and provides AI-generated cleaning suggestions with pandas code
2. **Feature Suggester**: Generates domain-specific feature engineering recommendations
3. **ML Performance Debugger**: Diagnoses machine learning model performance issues
4. **SQL Translator**: Converts SQL queries between different database dialects
5. **Business Metrics Designer**: Creates KPI definitions and SQL queries based on business goals

### Core Frontend Components
- **ParticleBackground**: Animated particle system for visual appeal
- **Navigation**: Responsive navigation with authentication state
- **ToolCard**: Reusable component for displaying tool information
- **FileUpload**: Drag-and-drop file upload with validation
- **CodeEditor**: Syntax-highlighted code display for Python/SQL

### Authentication System
- **Provider**: Replit Auth for seamless integration
- **Session Management**: PostgreSQL-backed sessions with connect-pg-simple
- **User Flow**: Automatic authentication check with fallback to landing page

## Data Flow

1. **User Authentication**: Replit Auth handles login/logout with session persistence
2. **Tool Selection**: Users choose from available AI tools on the dashboard
3. **Data Input**: Users upload files or provide text input depending on the tool
4. **AI Processing**: Backend calls OpenAI API with structured prompts for analysis
5. **Results Display**: Frontend shows AI-generated suggestions, code, and insights
6. **Usage Tracking**: All tool usage is logged for analytics and user history

### File Processing Flow
1. File upload via Multer middleware (max 10MB, CSV/Excel only)
2. File validation and temporary storage
3. Data extraction and preprocessing
4. AI analysis via OpenAI API
5. Structured response with suggestions and generated code
6. Cleanup of temporary files

## External Dependencies

### AI Services
- **DeepSeek API**: Primary AI provider for intelligent data cleaning recommendations
- **OpenAI API**: Alternative AI provider for advanced features
- **Fallback System**: Rule-based recommendations when API keys not available

### Database Services
- **Neon Database**: Serverless PostgreSQL hosting
- **Connection**: WebSocket-based connection via @neondatabase/serverless

### Authentication
- **Replit Auth**: OIDC-based authentication system
- **Session Storage**: PostgreSQL with automatic cleanup

### UI Libraries
- **Radix UI**: Headless UI components for accessibility
- **Tailwind CSS**: Utility-first CSS framework
- **Lucide React**: Icon library for consistent iconography

## Deployment Strategy

### Development Environment
- **Replit Integration**: Native Replit development with live reload
- **Vite Dev Server**: Fast HMR and development experience
- **Database**: Neon development database with migrations

### Production Build
- **Frontend**: Vite production build with optimization
- **Backend**: ESBuild bundling for Node.js deployment
- **Database**: Drizzle migrations for schema management
- **Environment**: Environment variables for API keys and database URLs

### Architecture Decisions

#### Monorepo Structure
- **Problem**: Managing frontend and backend in a single repository
- **Solution**: Unified workspace with shared TypeScript configuration
- **Benefits**: Simplified deployment, shared types, consistent tooling

#### Database Choice
- **Problem**: Need for reliable, scalable database with good TypeScript support
- **Solution**: PostgreSQL with Drizzle ORM via Neon
- **Benefits**: Type safety, serverless scaling, familiar SQL interface

#### AI Integration Strategy
- **Problem**: Complex AI prompts and response handling
- **Solution**: Structured OpenAI API integration with typed interfaces
- **Benefits**: Consistent responses, error handling, extensible for new tools

#### Authentication Architecture
- **Problem**: Secure user authentication without custom implementation
- **Solution**: Replit Auth with PostgreSQL session storage
- **Benefits**: Built-in security, seamless Replit integration, persistent sessions