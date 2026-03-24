from django.db import models
from django.contrib.auth.models import User


class Document(models.Model):
    """Store metadata about uploaded documents."""
    
    DOCUMENT_TYPE_CHOICES = [
        ('pdf', 'PDF Document'),
        ('text', 'Text File'),
        ('guide', 'Game Design Guide'),
        ('other', 'Other'),
    ]
    
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    document_type = models.CharField(max_length=50, choices=DOCUMENT_TYPE_CHOICES)
    file = models.FileField(upload_to='documents/')
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='documents')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_processed = models.BooleanField(default=False)
    is_indexed = models.BooleanField(default=False)

    class Meta:
        verbose_name = "Document"
        verbose_name_plural = "Documents"
        db_table = 'knowledge_document'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['uploaded_by', '-created_at']),
            models.Index(fields=['is_processed']),
            models.Index(fields=['is_indexed']),
        ]

    def __str__(self):
        return self.title


class DocumentChunk(models.Model):
    """Store text chunks extracted from documents for vector representation."""
    
    document = models.ForeignKey(Document, on_delete=models.CASCADE, related_name='chunks')
    chunk_index = models.IntegerField(help_text="Position of chunk within document")
    text = models.TextField()
    tokens_count = models.IntegerField(default=0)
    pinecone_id = models.CharField(max_length=255, unique=True, help_text="Pinecone vector ID",null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Document Chunk"
        verbose_name_plural = "Document Chunks"
        db_table = 'knowledge_document_chunk'
        indexes = [
            models.Index(fields=['document']),
            models.Index(fields=['pinecone_id']),
        ]
        unique_together = [('document', 'chunk_index')]

    def __str__(self):
        return f"Chunk {self.chunk_index} of {self.document.title}"


class InterviewQuestion(models.Model):
    """Structured interview questions stored in relational database."""
    
    QUESTION_TYPE_CHOICES = [
        ('design_principle', 'Design Principle'),
        ('gameplay', 'Gameplay'),
        ('art_direction', 'Art Direction'),
        ('narrative', 'Narrative'),
        ('production', 'Production'),
        ('team_fit', 'Team Fit'),
        ('experience', 'Experience'),
    ]
    
    DIFFICULTY_CHOICES = [
        ('easy', 'Easy'),
        ('medium', 'Medium'),
        ('hard', 'Hard'),
    ]
    
    question_text = models.TextField()
    question_type = models.CharField(max_length=50, choices=QUESTION_TYPE_CHOICES)
    difficulty = models.CharField(max_length=20, choices=DIFFICULTY_CHOICES, default='medium')
    suggested_answer = models.TextField(blank=True)
    keywords = models.JSONField(default=list, help_text="Relevant keywords for this question")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Interview Question"
        verbose_name_plural = "Interview Questions"
        db_table = 'knowledge_interview_question'
        indexes = [
            models.Index(fields=['question_type']),
            models.Index(fields=['difficulty']),
        ]

    def __str__(self):
        return self.question_text[:100]


class GameArchetype(models.Model):
    """Game character archetypes and design frameworks."""
    
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField()
    traits = models.JSONField(default=list, help_text="List of characteristic traits")
    skills = models.JSONField(default=list, help_text="Associated skills")
    lore = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Game Archetype"
        verbose_name_plural = "Game Archetypes"
        db_table = 'knowledge_game_archetype'

    def __str__(self):
        return self.name


class StatSystem(models.Model):
    """Game stat systems and constraints."""
    
    name = models.CharField(max_length=255, unique=True)
    description = models.TextField()
    stats = models.JSONField(default=dict, help_text="Dictionary of stat definitions")
    min_value = models.IntegerField(default=0)
    max_value = models.IntegerField(default=100)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Stat System"
        verbose_name_plural = "Stat Systems"
        db_table = 'knowledge_stat_system'

    def __str__(self):
        return self.name
