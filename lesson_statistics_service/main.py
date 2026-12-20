from concurrent.futures import ThreadPoolExecutor

import grpc

from lesson_statistics_service import statistics_pb2, statistics_pb2_grpc


class LessonStatisticsService(statistics_pb2_grpc.LessonStatisticsServicer):
    def Calculate(self, request, context):
        print("[gRPC] Получены длительности занятий")
        count = 0
        total = 0
        for r in request:
            count += 1
            total += r.minutes
        average = total / count if count else 0
        print(f"[gRPC] Занятий: {count}, всего минут: {total}, среднее: {average}")
        return statistics_pb2.StatisticsResponse(
            lesson_count=count, total_minutes=total, average_minutes=average)


if __name__ == "__main__":
    server = grpc.server(ThreadPoolExecutor(max_workers=4))
    statistics_pb2_grpc.add_LessonStatisticsServicer_to_server(LessonStatisticsService(), server)
    server.add_insecure_port("0.0.0.0:50051")
    server.start()
    print("[gRPC] Сервис запущен на порту 50051")
    server.wait_for_termination()
