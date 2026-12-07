
-- =========================================
-- MULTI-AGENT RMG PROJECT
-- DATABASE: rmg_db
-- =========================================

-- 1. Associates table
CREATE TABLE IF NOT EXISTS associates (
    associate_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    experience NUMERIC(4,1) NOT NULL CHECK (experience >= 0),
    location VARCHAR(100),
    availability_status VARCHAR(20) NOT NULL
        CHECK (availability_status IN ('Available', 'Allocated', 'Partially Available'))
);


-- 2. Skills master table
CREATE TABLE IF NOT EXISTS skills (
    skill_id SERIAL PRIMARY KEY,
    skill_name VARCHAR(100) NOT NULL UNIQUE
);


-- 3. Associate-Skills mapping table
CREATE TABLE IF NOT EXISTS associate_skills (
    associate_id INT NOT NULL,
    skill_id INT NOT NULL,
    proficiency VARCHAR(20),

    PRIMARY KEY (associate_id, skill_id),

    FOREIGN KEY (associate_id)
        REFERENCES associates(associate_id)
        ON DELETE CASCADE,

    FOREIGN KEY (skill_id)
        REFERENCES skills(skill_id)
        ON DELETE CASCADE,

    CHECK (
        proficiency IS NULL OR
        proficiency IN ('Beginner', 'Intermediate', 'Advanced', 'Expert')
    )
);


-- 4. Projects table
CREATE TABLE IF NOT EXISTS projects (
    project_id SERIAL PRIMARY KEY,
    project_name VARCHAR(150) NOT NULL UNIQUE,
    project_status VARCHAR(30) NOT NULL
        CHECK (project_status IN ('Active', 'Planning', 'Completed'))
);


-- 5. Project requirements table
CREATE TABLE IF NOT EXISTS project_requirements (
    requirement_id SERIAL PRIMARY KEY,
    project_id INT NOT NULL,
    required_skill VARCHAR(100) NOT NULL,
    minimum_experience NUMERIC(4,1) NOT NULL DEFAULT 0,
    resources_required INT NOT NULL DEFAULT 1,

    FOREIGN KEY (project_id)
        REFERENCES projects(project_id)
        ON DELETE CASCADE,

    CHECK (minimum_experience >= 0),
    CHECK (resources_required > 0)
);


-- =========================================
-- INDEXES FOR COMMON SEARCH OPERATIONS
-- =========================================

CREATE INDEX IF NOT EXISTS idx_associates_availability
ON associates(availability_status);

CREATE INDEX IF NOT EXISTS idx_associates_location
ON associates(location);

CREATE INDEX IF NOT EXISTS idx_associate_skills_skill
ON associate_skills(skill_id);

CREATE INDEX IF NOT EXISTS idx_project_requirements_project
ON project_requirements(project_id);
