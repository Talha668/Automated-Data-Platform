from django.db import models






class CryptoPrice(models.Model):
    """
    Model representing cleaned cryptocurrency price data.
    This matches the structure created by the panda pipeline.
    """
    id = models.CharField(max_length=100, primary_key=True)   # e.g., 'bitcoin'
    symbol = models.CharField(max_length=20, db_index=True)   # e.g., 'btc
    name = models.CharField(max_length=100, db_index=True)    # e.g., 'Bitcoin'
    current_price = models.DecimalField(max_digits=20, decimal_places=2)
    market_cap = models.DecimalField(max_digits=30, decimal_places=2, default=0)
    last_updated = models.DateTimeField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-last_updated', '-market_cap']
        indexes = [
            models.Index(fields=['symbol', 'last_updated']),
            models.Index(fields=['name', 'last_updated']),
        ]
        verbose_name = 'Crypto Price'
        verbose_name_plural = 'Crypto Prices'

    def __str__(self):
        return f"{self.name} ({self.symbol.upper()}) - ${self.current_price}"


class PipelineExecutionLog(models.Model):
    """
    Track pipeline execution history for monitoring and debugging.
    """        
    STATUS_CHOICES = [
        ('running', 'Running'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    ]

    task_id = models.CharField(max_length=225, unique=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='running')
    records_processed = models.IntegerField(default=0)
    error_message = models.TextField(blank=True, null=True)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ['-started_at']
        verbose_name = 'Pipeline Execution Log'
        verbose_name_plural = 'Pipeline Execution Logs'

    def __str__(self):
        return f"Pipeline {self.task_id} - {self.status}"