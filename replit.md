# AI Data Tools Application

## Overview

This is a complete full-stack web application that provides 5 AI-powered data science tools to help data scientists and analysts with common tasks. The application uses Django backend with HTML/CSS/JS frontend and features a modern cyberpunk/glass morphism design with particle animations. All tools are fully functional with intelligent fallback systems and AI-powered capabilities when API keys are provided.

**Status**: ✅ COMPLETE - All 5 AI tools fully implemented and tested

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

### AI-Powered Tools (All Complete ✅)
1. **Data Janitor**: ✅ Analyzes uploaded CSV/Excel files and provides AI-generated cleaning suggestions with pandas code. Full end-to-end functionality with file upload, analysis, and downloadable results.
2. **Feature Suggester**: ✅ Generates domain-specific feature engineering recommendations with ready-to-use pandas code across mathematical, temporal, categorical, and domain-specific categories.
3. **ML Performance Debugger**: ✅ Diagnoses machine learning model performance issues for both classification and regression with actionable recommendations and code suggestions.
4. **SQL Translator**: ✅ Converts SQL queries between different database dialects (MySQL, PostgreSQL, SQLite, Oracle, SQL Server) with compatibility analysis.
5. **Business Metrics Designer**: ✅ Creates KPI definitions and SQL queries based on business goals with dashboard visualization suggestions.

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
- **DeepSeek API**: ✅ Primary AI provider configured and working for all 5 tools (~$0.14 per 1M tokens)
- **OpenAI API**: Alternative AI provider for advanced features
- **Intelligent Fallback System**: ✅ Comprehensive rule-based recommendations when API keys not available - all tools work without API keys

### Current AI Integration Status
- ✅ DeepSeek API key configured via Replit Secrets
- ✅ All tools have intelligent fallback systems
- ✅ Automatic API detection and graceful degradation
- ✅ Cost-effective AI integration with timeout handling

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
- **Solution**: No authentication required - direct access to tools for maximum usability
- **Benefits**: Immediate access, no barriers to usage, focus on tool functionality

## Recent Changes (July 30, 2025)

### Complete Implementation ✅
- ✅ **Data Janitor**: Full implementation with file upload, AI analysis, cleaning recommendations, and downloadable results
- ✅ **Feature Suggester**: Complete with domain-specific feature engineering across 4 categories (mathematical, temporal, categorical, domain-specific)
- ✅ **ML Performance Debugger**: Comprehensive debugging for classification/regression with code suggestions
- ✅ **SQL Translator**: Multi-dialect translation with compatibility analysis
- ✅ **Business Metrics Designer**: KPI generation with SQL queries and dashboard suggestions

### Technical Achievements ✅
- ✅ DeepSeek API integration working across all tools
- ✅ Intelligent fallback systems ensure 100% functionality without API keys
- ✅ Modern cyberpunk UI with glass morphism effects and particle animations
- ✅ Comprehensive error handling and user feedback
- ✅ Mobile-responsive design across all tools
- ✅ End-to-end testing completed successfully

### Performance & Quality ✅
- ✅ All 5 tools tested and working correctly
- ✅ AI API timeout handling with graceful fallbacks
- ✅ Cost-effective AI integration (~$0.14 per 1M tokens)
- ✅ Clean, maintainable Django architecture
- ✅ Professional-grade UI/UX implementation