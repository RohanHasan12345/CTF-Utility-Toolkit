# ==========================================================
# DATABASE MODELS
# ==========================================================
# SQLAlchemy models describe the structure of our database
# tables using Python classes.
#
# For example:
#
# Python class  →  PostgreSQL table
# class User   →  users table
# ==========================================================
from sqlalchemy import Boolean, Integer, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

# ----------------------------------------------------------
# BASE CLASS
# ----------------------------------------------------------
# Every SQLAlchemy model will inherit from this class.
#
# SQLAlchemy uses this Base class to keep track of all the
# tables that belong to our application.
# ----------------------------------------------------------
class base(DeclarativeBase):
    pass

# ----------------------------------------------------------
# USER TABLE
# ----------------------------------------------------------
# This table will store information about CTF participants.
#
# Later, we will use it for:
# - Registration
# - Login
# - Player identification
# - Scores
# - Solved challenges
# - Admin accounts
# ----------------------------------------------------------

class User(base):
    #postgresql tabel name
    __tablename__ = 'users'

    # ------------------------------------------------------
    # USER ID
    # ------------------------------------------------------
    # Unique number assigned to every user.
    #
    # primary_key=True means this uniquely identifies
    # each user.
    #
    # autoincrement=True means PostgreSQL automatically
    # generates the next ID.
    # ------------------------------------------------------
    id:Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    # ------------------------------------------------------
    # USERNAME
    # ------------------------------------------------------
    # The name the participant will use on the platform.
    # ------------------------------------------------------
    username:Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False
    )

    # ------------------------------------------------------
    # EMAIL
    # ------------------------------------------------------
    # User's email address.
    #
    # unique=True prevents two accounts from using the
    # same email address.
    # ------------------------------------------------------
    email:Mapped[str] = mapped_column(
        String(225),
        unique=True,
        nullable=False
    )

    # ------------------------------------------------------
    # PASSWORD HASH
    # ------------------------------------------------------
    # We will NEVER store the user's actual password.
    #
    # Later, the password will be converted into a secure
    # hash and only that hash will be stored here.
    # ------------------------------------------------------
    password_hash:Mapped[str] = mapped_column(
        String(225),
        nullable=False
    )

    # ------------------------------------------------------
    # ADMIN STATUS
    # ------------------------------------------------------
    # False = normal participant
    # True  = competition administrator
    # ------------------------------------------------------
    is_admin:Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )


# ==========================================================
# COMPETITION MODEL
# ==========================================================
# This table stores information about a CTF competition.
#
# Each competition has:
# - A name
# - A description
# - A start time
# - An end time
# - An active/inactive status
#
# Later, challenges will be connected to this competition.
# ==========================================================
from datetime import datetime
class Competition(base):
    __tablename__ = 'competitions'

    id: Mapped[int] = mapped_column(          # Every competition gets its own numeric ID.
        Integer,
        primary_key=True,
        autoincrement=True
    )

    name: Mapped[str] = mapped_column(             # COMPETITION NAME
        String(100),
        nullable=False
    )

    description: Mapped[str] = mapped_column(        #Explains what the competition is about.
        String(500),
        nullable=False
    )

    start_time: Mapped[datetime] = mapped_column(    # The backend will use this time to determine when the competition becomes active.
        DateTime(timezone=True),
        nullable=False
    )

    end_time: Mapped[datetime] = mapped_column(        # The backend will use this time to determine when the competition ends.
        DateTime(timezone=True),
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(             # Admin can use this to enable/disable the competition.
        Boolean,
        default=False,
        nullable=False
    )
    # ------------------------------------------------------
    # CANCELLATION STATUS
    # ------------------------------------------------------
    # False = Competition can run according to its dates.
    # True  = Competition has been cancelled by admin.
    #
    # Cancellation overrides the automatic date-based status.
    # ------------------------------------------------------

    is_cancelled: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False
    )

# ==========================================================
# COMPETITION PARTICIPANT MODEL
# ==========================================================
# This table connects users with competitions.
#
# Relationship:
#
#     One User → can join many Competitions
#     One Competition → can have many Users
#
# This is called a many-to-many relationship.
#
# The table also stores the user's score in that competition.
# ==========================================================
class CompetitionParticipants(base):
    __tablename__ = "competition_participants"

    id: Mapped[int] = mapped_column(      # Every participation record gets its own ID.
        Integer,
        primary_key=True,
        autoincrement=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )

    competition_id: Mapped[int] = mapped_column(
        ForeignKey("competitions.id"),
        nullable=False
    )

    score: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False
    )

# ==========================================================
# CHALLENGE MODEL
# ==========================================================
# This table stores the challenges available in a CTF.
#
# Every challenge belongs to one competition.
#
# Example:
#
#     Name:       Base64 Basics
#     Category:   Encoding
#     Difficulty: Easy
#     Points:     100
#
# The actual flag will NOT be stored as plaintext.
# We will store a secure hash of the flag instead.
# ==========================================================
class Challenge(base):
    __tablename__ = 'challenges'

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    competition_id: Mapped[int] = mapped_column(
        ForeignKey('competitions.id'),
        nullable=False
    )

    challenge_name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    challenge_description : Mapped[str] = mapped_column(
        String(2000),
        nullable=False
    )

    category: Mapped[str] = mapped_column(            # CATEGORYExamples:Encoding,Crypto,Forensics,Web,Recon,Misc
        String(50),
        nullable=False
    )

    difficulty: Mapped[str] = mapped_column(             #     Easy Medium Hard Expert
        String(20),
        nullable=False
    )

    points: Mapped[int] = mapped_column(         # Number of points awarded when this challenge is solved.
        Integer,
        nullable=False
    )

    # ------------------------------------------------------
    # FLAG HASH
    # ------------------------------------------------------
    # We store a hash of the correct flag rather than the
    # actual flag.
    #
    # When a participant submits a flag, the backend hashes
    # their submission and compares the hashes.
    # ------------------------------------------------------
    flag_hash: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

    # Machine-based challenges launch an isolated Docker container.
    machine_enabled: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    machine_image: Mapped[str | None] = mapped_column(String(255), nullable=True)
    instance_ttl_minutes: Mapped[int] = mapped_column(Integer, default=120, nullable=False)

    hint: Mapped[str] = mapped_column(
        String(1000),
        nullable=True
    )

    hint_penalty: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False
    )

    is_active :Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False
    )




class SolvedChallenge(base):
    __tablename__ = "solved_challenges"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )

    challenge_id: Mapped[int] = mapped_column(
        ForeignKey("challenges.id"),
        nullable=False
    )

    competition_id: Mapped[int] = mapped_column(
        ForeignKey("competitions.id"),
        nullable=False
    )

    solved_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False
    )

    points_awarded: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )



# ==========================================================
# HINT USAGE MODEL
# ==========================================================
# Tracks which users have revealed hints for which challenges.
#
# Each user can reveal a particular challenge's hint only once.
# This prevents repeated hint requests from deducting points
# multiple times.
# ==========================================================

class HintUsage(base):
    __tablename__ = "hint_usage"

    # Prevent duplicate hint usage records for the same user
    # and challenge.
    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "challenge_id",
            name="unique_user_challenge_hint"
        ),
    )

    # Unique ID for each hint usage record.
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    # User who revealed the hint.
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.id"),
        nullable=False
    )

    # Challenge whose hint was revealed.
    challenge_id: Mapped[int] = mapped_column(
        ForeignKey("challenges.id"),
        nullable=False
    )

    # Competition associated with this challenge.
    competition_id: Mapped[int] = mapped_column(
        ForeignKey("competitions.id"),
        nullable=False
    )

    # Date and time when the hint was revealed.
    used_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=datetime.utcnow,
        nullable=False
    )


# ==========================================================
# MACHINE CHALLENGE INSTANCE
# ==========================================================
# One row represents one participant's private Docker machine.
# The raw flag is injected into the container at runtime; only
# its SHA-256 hash is stored in this table.
# ==========================================================
class ChallengeInstance(base):
    __tablename__ = "challenge_instances"
    __table_args__ = (
        UniqueConstraint("docker_container_id", name="uq_instance_container_id"),
    )

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    challenge_id: Mapped[int] = mapped_column(ForeignKey("challenges.id"), nullable=False, index=True)
    competition_id: Mapped[int] = mapped_column(ForeignKey("competitions.id"), nullable=False, index=True)
    docker_container_id: Mapped[str] = mapped_column(String(128), nullable=False)
    status: Mapped[str] = mapped_column(String(20), default="running", nullable=False)
    flag_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    stopped_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
